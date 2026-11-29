import sys, random, math
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from search import *
from qiskit.circuit import QuantumCircuit as QC
_mv = QC(2); _mv.cx(0, 1); _mv.cx(1, 0)
MOVE_M = Operator(_mv).data

MAXD = 90
HREM = 0.0
EAGER = False

def adjp(p, q):
    return q in NB[p]

def beam_region(n, edges, reg, pos0_list, B, lam, radj):
    regset = set(reg)
    redges = sorted({tuple(sorted((q, r))) for q in reg for r in radj[q]})
    REM0 = frozenset(frozenset(e) for e in edges)
    # state: (score, cost, pos tuple, rem frozenset, ops tuple)
    states = []
    for pos0 in pos0_list:
        pos = tuple(pos0)
        rem = REM0
        ops = (('init', tuple(pos0)),)
        cost = 0.0
        states.append((0.0, cost, pos, rem, ops))
    best_done = None
    results = []
    for depth in range(MAXD):
        nxt = {}
        for score, cost, pos, rem, ops in states:
            occ = {p: l for l, p in enumerate(pos)}
            # completion check
            if all(adjp(pos[min(e)], pos[max(e)]) for e in rem):
                fc = cost + sum(2 * CZW[frozenset((pos[min(e)], pos[max(e)]))] for e in rem)
                fc += sum(RO[p] for p in pos)
                fops = list(ops) + [('zz', pos[min(e)], pos[max(e)]) for e in rem]
                results.append((fc, pos, fops))
                if not rem:
                    continue
            for (p, q) in redges:
                la, lb = occ.get(p), occ.get(q)
                if la is None and lb is None:
                    continue
                newpos = list(pos)
                newops = list(ops)
                nrem = set(rem)
                c = cost
                moved = {la, lb} - {None}
                # forced executions of adjacent edges touching moved logicals
                for e in list(nrem):
                    if e & moved and adjp(pos[min(e)], pos[max(e)]):
                        if la is not None and lb is not None and e == frozenset((la, lb)):
                            continue
                        a, b = sorted(e)
                        newops.append(('zz', pos[a], pos[b]))
                        c += 2 * CZW[frozenset((pos[a], pos[b]))]
                        nrem.discard(e)
                if la is not None and lb is not None:
                    if frozenset((la, lb)) in nrem:
                        nrem.discard(frozenset((la, lb)))
                        newops.append(('zzswap', p, q))
                    else:
                        newops.append(('swap', p, q))
                    c += 3 * CZW[frozenset((p, q))]
                    newpos[la], newpos[lb] = q, p
                else:
                    if la is not None:
                        newpos[la] = q
                        newops.append(('move', p, q))
                    else:
                        newpos[lb] = p
                        newops.append(('move', q, p))
                    c += 2 * CZW[frozenset((p, q))]
                newpos = tuple(newpos)
                if EAGER:
                    for e in list(nrem):
                        a, b = sorted(e)
                        if adjp(newpos[a], newpos[b]):
                            newops.append(('zz', newpos[a], newpos[b]))
                            c += 2 * CZW[frozenset((newpos[a], newpos[b]))]
                            nrem.discard(e)
                h = sum(max(0, dist_adj(newpos[min(e)], newpos[max(e)]) - 1) for e in nrem) + HREM * len(nrem)
                sc = c + lam * h
                key = (newpos, frozenset(nrem))
                if key not in nxt or nxt[key][0] > sc:
                    nxt[key] = (sc, c, newpos, frozenset(nrem), tuple(newops))
        if not nxt:
            break
        states = sorted(nxt.values(), key=lambda s: s[0])[:B]
    results.sort(key=lambda r: r[0])
    return results

_DIST = {}
def dist_adj(p, q):
    if (p, q) in _DIST:
        return _DIST[(p, q)]
    return 99

def setup_dist(reg, radj):
    for s in reg:
        d = {s: 0}; dq = [s]; i = 0
        while i < len(dq):
            x = dq[i]; i += 1
            for y in radj[x]:
                if y not in d:
                    d[y] = d[x] + 1; dq.append(y)
        for t, v in d.items():
            _DIST[(s, t)] = v


def build_from_ops(ops, final):
    qc = QuantumCircuit(133)
    for op in ops:
        kind = op[0]
        if kind == 'init':
            for p in op[1]:
                qc.h(p)
        elif kind == 'zz':
            qc.rzz(2 * GAMMA, op[1], op[2])
        elif kind == 'swap':
            qc.swap(op[1], op[2])
        elif kind == 'move':
            qc.unitary(MOVE_M, [op[1], op[2]])
        elif kind == 'zzswap':
            m = Operator(SwapGate()).data @ Operator(RZZGate(2 * GAMMA)).data
            qc.unitary(m, [op[1], op[2]])
    for p in final:
        qc.rx(2 * BETA, p)
    return qc

def ops_cz(ops):
    return sum({'zz': 2, 'swap': 3, 'zzswap': 3, 'move': 2}.get(o[0], 0) for o in ops)

def final_esp(ops, final, seeds=(0, 1, 2)):
    qc = build_from_ops(ops, final)
    best = None
    for s in seeds:
        t = transpile(qc, FakeTorino(), initial_layout=list(range(133)), optimization_level=3, seed_transpiler=s)
        e = esp(t, final)
        if best is None or e > best[0]:
            best = (e, s, t)
    return best
