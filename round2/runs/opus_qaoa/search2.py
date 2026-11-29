import math, random, collections
from search import W, RO, SX, ADJ, bfs_dist
from common import *

def inv_sets(par, n):
    # returns R[a] = bitmask over wires whose XOR of par == e_a
    m = len(par)
    rows = [(par[i], 1 << i) for i in range(m)]
    piv = {}
    for v, s in rows:
        for b, (pv, ps) in piv.items():
            if v >> b & 1: v ^= pv; s ^= ps
        if v == 0: continue
        b = (v & -v).bit_length() - 1
        # reduce existing pivots
        for bb in list(piv):
            pv, ps = piv[bb]
            if pv >> b & 1: piv[bb] = (pv ^ v, ps ^ s)
        piv[b] = (v, s)
    return [piv[a][1] if a in piv else None for a in range(n)]

def make_beam(E, nodes, n, dw=lambda d: 2*d-1, anc=()):
    nodes = list(nodes); m = len(nodes)
    idx = {q: k for k, q in enumerate(nodes)}
    D = bfs_dist(nodes)
    Dc = [[dw(D[nodes[i]].get(nodes[j], 99)) if i != j else 0 for j in range(m)] for i in range(m)]
    dedges = [(idx[a], idx[b], W[(a, b)]) for (a, b) in W if a in idx and b in idx]
    avgw = sum(x[2] for x in dedges) / len(dedges)
    emask = [(1 << i) | (1 << j) for i, j in E]
    eid = {e: k for k, e in enumerate(emask)}
    full = (1 << len(E)) - 1
    mstc = {}
    def mst(S):
        r = mstc.get(S)
        if r is not None: return r
        L = [i for i in range(m) if S >> i & 1]
        if len(L) <= 1: r = 0
        else:
            inT = [L[0]]; rest = L[1:]; r = 0
            best = {j: Dc[L[0]][j] for j in rest}
            while best:
                j = min(best, key=best.get); r += best.pop(j)
                for k in best:
                    if Dc[j][k] < best[k]: best[k] = Dc[j][k]
        mstc[S] = r
        return r
    def h(par, cov):
        R = inv_sets(par, n)
        tot = 0
        for k, (i, j) in enumerate(E):
            if cov >> k & 1: continue
            tot += mst(R[i] ^ R[j])
        return tot
    def run(layout, width=100, lam=1.0, seed=0, noise=0.0, maxsteps=300):
        rng = random.Random(seed)
        par0 = [0]*m
        for l, p in enumerate(layout): par0[idx[p]] = 1 << l
        for k, a in enumerate(anc): par0[idx[a]] = 1 << (n + k)
        beamL = [(0.0, (tuple(par0), 0), ())]
        for step in range(maxsteps):
            cand = {}
            for g, (par, cov), seq in beamL:
                for (c, t, wgt) in dedges:
                    np_ = list(par); np_[t] ^= par[c]
                    k = eid.get(np_[t]); ncov = cov; newp = False
                    if k is not None and not (cov >> k & 1):
                        ncov |= 1 << k; newp = True
                    key = (tuple(np_), ncov); ng = g + wgt
                    old = cand.get(key)
                    if old is not None and old[0] <= ng: continue
                    cand[key] = (ng, (seq, (nodes[c], nodes[t], newp)))
            scored = []
            for key, (g, seq) in cand.items():
                if key[1] == full:
                    out = []
                    while seq: seq, x = seq; out.append(x)
                    return g, out[::-1]
                f = g + lam * avgw * h(*key) + noise * rng.random() * avgw
                scored.append((f, g, key, seq))
            scored.sort(key=lambda x: x[0])
            beamL = [(g, key, seq) for f, g, key, seq in scored[:width]]
        return None
    return run
