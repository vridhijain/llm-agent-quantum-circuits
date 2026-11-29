"""100-qubit GHZ state on FakeTorino (Heron r1, 133 qubits).

Construction:
  * Choose a connected set S of 64 physical qubits and a spanning tree T of S
    on the device coupling graph. Cost = -log(ESP contribution): readout error
    of each qubit, two sx errors per qubit (two Hadamards per CNOT target), and
    the cz error of each tree edge. Dead cz edges (error 1.0) and dead qubits
    are excluded. Search: greedy Prim-style growth from every seed qubit, then
    simulated annealing on the best few candidates (fixed RNG seed).
  * GHZ = H on the root, then CNOT(parent -> child) along the tree in BFS order.
    Each CNOT is H_t CZ H_t, and H = RZ(pi/2) SX RZ(pi/2) (global phase dropped),
    so the circuit uses only rz, sx and cz, all on coupling-map edges.
"""
import math
import random
from collections import deque

from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

N_QUBITS = 100
DEVICE_QUBITS = 133
ANNEAL_ITERS = 30000
ANNEAL_STARTS = 6
RNG_SEED = 12345


def _costs(t):
    c = {}
    for q in range(DEVICE_QUBITS):
        ro = t["measure"][(q,)].error or 0.0
        sx = t["sx"][(q,)].error or 0.0
        c[q] = -math.log(1 - min(ro, 0.999)) - 2 * math.log(1 - min(sx, 0.999))
    e = {}
    adj = {q: set() for q in range(DEVICE_QUBITS)}
    for a, b in t["cz"].keys():
        err = t["cz"][(a, b)].error
        if err is None or err >= 1.0:
            continue
        e[(a, b)] = e[(b, a)] = -math.log(1 - err)
        adj[a].add(b)
        adj[b].add(a)
    dead = {q for q in range(DEVICE_QUBITS) if (t["measure"][(q,)].error or 0.0) >= 1.0}
    return c, e, adj, dead


def _total(S, tree, c):
    return sum(c[v] for v in S) + sum(w for _, _, w in tree)


def _grow(seed, n, c, e, adj, dead):
    S = {seed}
    tree = []
    best = {}  # candidate -> (edge weight, tree neighbour)

    def refresh(u):
        for x in adj[u]:
            if x in S or x in dead:
                continue
            w = e[(u, x)]
            if x not in best or w < best[x][0]:
                best[x] = (w, u)

    refresh(seed)
    while len(S) < n:
        if not best:
            return None
        x = min(best, key=lambda y: c[y] + best[y][0])
        w, u = best.pop(x)
        S.add(x)
        tree.append((u, x, w))
        refresh(x)
    return S, tree


def _anneal(S, tree, c, e, adj, dead, iters, rng):
    cur = _total(S, tree, c)
    best = (cur, set(S), list(tree))
    t0 = 0.02
    for it in range(iters):
        temp = t0 * (1 - it / iters) + 1e-6
        deg = {v: 0 for v in S}
        for a, b, _ in tree:
            deg[a] += 1
            deg[b] += 1
        leaves = [v for v in S if deg[v] == 1]
        leaf = rng.choice(leaves)
        s2 = S - {leaf}
        tree2 = [x for x in tree if leaf not in x[:2]]
        front = [x for u in s2 for x in adj[u] if x not in s2 and x not in dead and x != leaf]
        if not front:
            continue
        x = rng.choice(front)
        bw = min(((e[(u, x)], u) for u in adj[x] if u in s2), default=None)
        if bw is None:
            continue
        s3 = s2 | {x}
        tree3 = tree2 + [(bw[1], x, bw[0])]
        new = _total(s3, tree3, c)
        if new < cur or rng.random() < math.exp(-(new - cur) / temp):
            S, tree, cur = s3, tree3, new
            if cur < best[0]:
                best = (cur, set(S), list(tree))
    return best[1], best[2]


def _design(n, t):
    c, e, adj, dead = _costs(t)
    cands = []
    for seed in range(DEVICE_QUBITS):
        if seed in dead:
            continue
        g = _grow(seed, n, c, e, adj, dead)
        if g is not None:
            S, tree = g
            cands.append((_total(S, tree, c), seed, S, tree))
    cands.sort(key=lambda z: (z[0], z[1]))
    rng = random.Random(RNG_SEED)
    best = None
    for tot, _, S, tree in cands[:ANNEAL_STARTS]:
        if best is None or tot < best[0]:
            best = (tot, S, tree)
        S2, tree2 = _anneal(set(S), list(tree), c, e, adj, dead, ANNEAL_ITERS, rng)
        tot2 = _total(S2, tree2, c)
        if tot2 < best[0]:
            best = (tot2, S2, tree2)
    return best[1], best[2]


def _h(qc, q):
    # H = RZ(pi/2) SX RZ(pi/2) up to global phase
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)


def _cx(qc, control, target):
    # CNOT = H_t CZ H_t
    _h(qc, target)
    qc.cz(control, target)
    _h(qc, target)


def build():
    t = FakeTorino().target
    S, tree = _design(N_QUBITS, t)
    adjl = {}
    for a, b, _ in tree:
        adjl.setdefault(a, []).append(b)
        adjl.setdefault(b, []).append(a)
    root = min(S)
    qc = QuantumCircuit(DEVICE_QUBITS)
    _h(qc, root)
    seen = {root}
    queue = deque([root])
    while queue:
        u = queue.popleft()
        for v in adjl.get(u, []):
            if v not in seen:
                seen.add(v)
                queue.append(v)
                _cx(qc, u, v)
    return {"circuit": qc, "output_qubits": sorted(S)}
