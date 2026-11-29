import math, random
import numpy as np
from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

N = 32

def _data():
    t = FakeTorino().target
    n = t.num_qubits
    cz = {}
    for (a, b), p in t['cz'].items():
        if a < b and p is not None and p.error is not None and p.error < 0.5:
            cz[(a, b)] = p.error
    sx = [t['sx'][(q,)].error for q in range(n)]
    ro = [t['measure'][(q,)].error for q in range(n)]
    return n, cz, sx, ro

def _mst(nodes, W, ncost):
    # Prim; returns (cost, edges as (parent, child)) rooted at best node chosen by caller
    nodes = list(nodes)
    s = set(nodes)
    start = nodes[0]
    seen = {start}
    edges = []
    tot = 0.0
    cand = {}
    for v, w in W[start].items():
        if v in s:
            cand[v] = (w, start)
    while len(seen) < len(nodes):
        if not cand:
            return None
        v = min(cand, key=lambda k: cand[k][0])
        w, p = cand.pop(v)
        seen.add(v); edges.append((p, v)); tot += w
        for u, wu in W[v].items():
            if u in s and u not in seen and (u not in cand or cand[u][0] > wu):
                cand[u] = (wu, v)
    return tot, edges

def _select(seed=1, iters=6000):
    n, cz, sx, ro = _data()
    L = lambda e: -math.log(1 - e)
    W = {q: {} for q in range(n)}
    for (a, b), e in cz.items():
        W[a][b] = L(e) ; W[b][a] = L(e)
    ncost = [L(ro[q]) + 2 * L(sx[q]) for q in range(n)]
    adj = {q: set(W[q]) for q in range(n)}
    rnd = random.Random(seed)
    def cost(S):
        r = _mst(S, W, ncost)
        if r is None: return None
        return r[0] + sum(ncost[q] for q in S), r[1]
    # greedy start: grow from best seed
    best = None
    for s0 in sorted(range(n), key=lambda q: ncost[q])[:10]:
        S = {s0}
        while len(S) < N:
            fr = {v for u in S for v in adj[u]} - S
            v = min(fr, key=lambda v: ncost[v] + min(W[v][u] for u in adj[v] if u in S))
            S.add(v)
        c = cost(S)
        if best is None or c[0] < best[0]:
            best = (c[0], S)
    cur_c, cur = best
    bc, bS = cur_c, set(cur)
    T = 0.05
    for i in range(iters):
        T = 0.05 * (1 - i / iters) + 1e-4
        out = rnd.choice(sorted(cur))
        fr = list({v for u in cur for v in adj[u]} - cur)
        inn = rnd.choice(fr)
        S = (cur - {out}) | {inn}
        c = cost(S)
        if c is None: continue
        if c[0] < cur_c or rnd.random() < math.exp((cur_c - c[0]) / T):
            cur, cur_c = S, c[0]
            if cur_c < bc: bc, bS = cur_c, set(cur)
    return bS

def build():
    n, cz, sx, ro = _data()
    L = lambda e: -math.log(1 - e)
    W = {q: {} for q in range(n)}
    for (a, b), e in cz.items():
        W[a][b] = L(e); W[b][a] = L(e)
    S = _select()
    # choose root minimizing nothing special: pick lowest sx root
    tot, _ = _mst(S, W, None)
    nodes = sorted(S)
    root = min(nodes, key=lambda q: sx[q])
    # re-root MST at root via BFS
    _, edges = _mst([root] + [q for q in nodes if q != root], W, None)
    qc = QuantumCircuit(n)
    def h(q):
        qc.rz(math.pi / 2, q); qc.sx(q); qc.rz(math.pi / 2, q)
    h(root)
    out = [root]
    for p, c in edges:  # Prim order: parent already placed
        h(c); qc.cz(p, c); h(c)
        out.append(c)
    return {"circuit": qc, "output_qubits": out}
