import sys, random, math, time
from collections import deque
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from common import *
from qiskit import QuantumCircuit, transpile
from qiskit.circuit.library import UnitaryGate
from qiskit.quantum_info import Operator
from qiskit.circuit.library import RZZGate, SwapGate

CZW = {}
for (a, b) in COUPLING:
    e = TARGET['cz'][(a, b)].error if (a, b) in TARGET['cz'] else 1.0
    if (b, a) in TARGET['cz']:
        e = min(e, TARGET['cz'][(b, a)].error)
    CZW[frozenset((a, b))] = -math.log(max(1e-9, 1 - e))
RO = {q: -math.log(1 - TARGET['measure'][(q,)].error) for q in range(133)}
SXW = {q: -math.log(1 - TARGET['sx'][(q,)].error) for q in range(133)}
NB = {q: set() for q in range(133)}
for a, b in COUPLING:
    NB[a].add(b); NB[b].add(a)

def grow(K, rng):
    start = rng.randrange(133)
    reg = {start}
    while len(reg) < K:
        front = set()
        for q in reg:
            for r in NB[q]:
                if r not in reg:
                    front.add(r)
        cand = sorted(front, key=lambda r: min(CZW[frozenset((r, s))] for s in reg if frozenset((r, s)) in CZW) + rng.random() * 0.5)
        reg.add(cand[0] if rng.random() < 0.6 else rng.choice(cand))
    return sorted(reg)

def region_graph(reg):
    rs = set(reg)
    radj = {q: [r for r in NB[q] if r in rs] for q in reg}
    redges = sorted({tuple(sorted((q, r))) for q in reg for r in radj[q]})
    dist = {}
    for s in reg:
        d = {s: 0}; dq = deque([s])
        while dq:
            x = dq.popleft()
            for y in radj[x]:
                if y not in d:
                    d[y] = d[x] + 1; dq.append(y)
        dist[s] = d
    return radj, redges, dist

def schedule(n, edges, reg, pos0, rng, noise, radj, redges, dist, maxsteps=400):
    pos = list(pos0)
    occ = {p: l for l, p in enumerate(pos)}
    remaining = [frozenset(e) for e in edges]
    ops = []
    steps = 0
    while remaining:
        while True:
            ex = [e for e in remaining if dist[pos[min(e)]].get(pos[max(e)]) == 1 or
                  dist[pos[sorted(e)[0]]].get(pos[sorted(e)[1]]) == 1]
            if not ex:
                break
            rng.shuffle(ex)
            ex.sort(key=lambda e: CZW[frozenset((pos[sorted(e)[0]], pos[sorted(e)[1]]))])
            e = ex[0]
            a, b = sorted(e)
            ops.append(('zz', pos[a], pos[b]))
            remaining.remove(e)
        if not remaining:
            break
        steps += 1
        if steps > maxsteps:
            return None
        best = None
        for (p, q) in redges:
            if p not in occ and q not in occ:
                continue
            newpos = list(pos)
            lp, lq = occ.get(p), occ.get(q)
            if lp is not None: newpos[lp] = q
            if lq is not None: newpos[lq] = p
            sc = sum(dist[newpos[min(e)]][newpos[max(e)]] for e in remaining)
            sc += noise * rng.random() + 0.3 * CZW[frozenset((p, q))]
            if best is None or sc < best[0]:
                best = (sc, p, q)
        _, p, q = best
        lp, lq = occ.get(p), occ.get(q)
        if lp is not None: pos[lp] = q
        if lq is not None: pos[lq] = p
        occ = {pp: l for l, pp in enumerate(pos)}
        ops.append(('swap', p, q))
    # merge adjacent swap+zz on same pair
    merged = []
    for op in ops:
        if merged and merged[-1][1:] == op[1:] and {merged[-1][0], op[0]} == {'zz', 'swap'}:
            merged[-1] = ('zzswap', op[1], op[2])
        else:
            merged.append(op)
    return merged, pos

def cost(ops, pos):
    c = 0.0
    for op in ops:
        w = CZW[frozenset((op[1], op[2]))]
        c += (2 if op[0] == 'zz' else 3) * w
    c += sum(RO[p] for p in pos)
    return c

def build_circuit(n, ops, pos0, final):
    qc = QuantumCircuit(133)
    for p in pos0:
        qc.h(p)
    for op in ops:
        kind, p, q = op
        if kind == 'zz':
            qc.rzz(2 * GAMMA, p, q)
        elif kind == 'swap':
            qc.swap(p, q)
        else:
            m = Operator(SwapGate()).data @ Operator(RZZGate(2 * GAMMA)).data
            qc.append(UnitaryGate(m), [p, q])
    for p in final:
        qc.rx(2 * BETA, p)
    return qc

def real_esp(ops, pos0, final, seed=0):
    qc = build_circuit(0, ops, pos0, final)
    t = transpile(qc, FakeTorino(), initial_layout=list(range(133)), optimization_level=3, seed_transpiler=seed)
    return t, esp(t, final)
