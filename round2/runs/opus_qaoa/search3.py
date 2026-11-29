import math, random, collections
from search import W, RO, SX, ADJ, bfs_dist
from search2 import inv_sets
from common import *

DEBUG=False
def inv_sets2(par, n):
    m = len(par)
    piv = {}; deps = []
    for i in range(m):
        v = par[i]; s = 1 << i
        if v == 0: continue
        for b, (pv, ps) in piv.items():
            if v >> b & 1: v ^= pv; s ^= ps
        if v == 0: deps.append(s); continue
        b = (v & -v).bit_length() - 1
        for bb in list(piv):
            pv, ps = piv[bb]
            if pv >> b & 1: piv[bb] = (pv ^ v, ps ^ s)
        piv[b] = (v, s)
    return [piv[a][1] if a in piv else None for a in range(n)], deps

def make_beam(E, nodes, n, dw=lambda d: 2*d-1, exw=1.0, sxw=1.0):
    nodes = list(nodes); m = len(nodes)
    idx = {q: k for k, q in enumerate(nodes)}
    D = bfs_dist(nodes)
    Dc = [[dw(D[nodes[i]].get(nodes[j], 99)) if i != j else 0 for j in range(m)] for i in range(m)]
    dedges = [(idx[a], idx[b], W[(a, b)]) for (a, b) in W if a in idx and b in idx]
    wmat = {(c, t): w for c, t, w in dedges}
    nbr = [[] for _ in range(m)]
    for c, t, w in dedges: nbr[c].append(t)
    def path(u, v):
        prev = {u: None}; q = [u]
        for x in q:
            if x == v: break
            for y in nbr[x]:
                if y not in prev: prev[y] = x; q.append(y)
        P = [v]
        while prev[P[-1]] is not None: P.append(prev[P[-1]])
        return P[::-1]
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
            r = 0
            best = {j: Dc[L[0]][j] for j in L[1:]}
            while best:
                j = min(best, key=best.get); r += best.pop(j)
                for k in best:
                    if Dc[j][k] < best[k]: best[k] = Dc[j][k]
        mstc[S] = r
        return r
    def h(par, cov):
        R, deps = inv_sets2(par, n)
        tot = 0
        for k, (i, j) in enumerate(E):
            if cov >> k & 1: continue
            tot += mst(R[i] ^ R[j])
        for d in deps: tot += exw * mst(d)
        return tot
    def run(layout, width=100, lam=1.0, seed=0, noise=0.0, maxsteps=300, macro=True, patience=8):
        MACROS = [((0,1),)] + ([((0,1),(0,1)), ((0,1),(1,0)), ((0,1),(1,0),(0,1))] if macro else [])
        rng = random.Random(seed)
        par0 = [0]*m
        for l, p in enumerate(layout): par0[idx[p]] = 1 << l
        sxc = [sxw*SX[q] for q in nodes]
        CC = (0, 0, 1, 1); TT = (0, 1, 0, 2)
        beamL = [(0.0, (tuple(par0), 0), (), (0,)*m)]
        closed = {}; bestcov = 0; stall = 0
        for step in range(maxsteps):
            cand = {}
            for g, (par, cov), seq, rl in beamL:
                for (c0, t0, wgt) in dedges:
                    for mac in MACROS:
                        np_ = list(par); ncov = cov; nrl = list(rl); ng = g; nseq = seq; ok = True
                        for (x, y) in mac:
                            c, t = (c0, t0) if x == 0 else (t0, c0)
                            if np_[c] == 0: ok = False; break
                            np_[t] ^= np_[c]
                            k = eid.get(np_[t]); newp = False
                            if k is not None and not (ncov >> k & 1):
                                ncov |= 1 << k; newp = True
                            ng += wgt + sxc[c]*CC[nrl[c]] + sxc[t]*TT[nrl[t]]
                            nrl[c] = 1; nrl[t] = 3 if newp else 2
                            nseq = (nseq, (nodes[c], nodes[t], newp))
                        if not ok: continue
                        key = (tuple(np_), ncov)
                        if key[0] == par and ncov == cov: continue
                        old = cand.get(key)
                        if old is not None and old[0] <= ng: continue
                        cg = closed.get(key)
                        if cg is not None and cg <= ng + 1e-12: continue
                        cand[key] = (ng, nseq, tuple(nrl))
            if stall >= patience:
                # route macros for pair edges
                for g, (par, cov), seq, rl in beamL:
                    R, deps = inv_sets2(par, n)
                    for k, (a, b) in enumerate(E):
                        if cov >> k & 1: continue
                        S = R[a] ^ R[b]
                        L = [i for i in range(m) if S >> i & 1]
                        if len(L) < 2: continue
                        for variant in range(2):
                            ops = []; pos = list(L); occ = list(range(m))
                            while len(pos) > 1:
                                bestp = None
                                for ii in range(len(pos)):
                                    for jj in range(len(pos)):
                                        if ii == jj: continue
                                        d = D[nodes[pos[ii]]][nodes[pos[jj]]]
                                        if bestp is None or d < bestp[0]: bestp = (d, ii, jj)
                                d, ii, jj = bestp
                                if variant == 1 and len(pos) == 2: ii, jj = jj, ii
                                P = path(pos[ii], pos[jj])
                                for z in range(len(P) - 2):
                                    x, y = P[z], P[z+1]; ops += [(x, y), (y, x), (x, y)]
                                    pos = [y if w == x else (x if w == y else w) for w in pos]
                                ops.append((P[-2], P[-1]))
                                pos = [w for w in pos if w != P[-2]]
                            np_ = list(par); ncov = cov; nrl = list(rl); ng = g; nseq = seq; ok = True
                            for (c, t) in ops:
                                if np_[c] == 0: continue
                                np_[t] ^= np_[c]
                                kk = eid.get(np_[t]); newp = False
                                if kk is not None and not (ncov >> kk & 1):
                                    ncov |= 1 << kk; newp = True
                                ng += wmat[(c, t)] + sxc[c]*CC[nrl[c]] + sxc[t]*TT[nrl[t]]
                                nrl[c] = 1; nrl[t] = 3 if newp else 2
                                nseq = (nseq, (nodes[c], nodes[t], newp))
                            if not ok: continue
                            key = (tuple(np_), ncov)
                            old = cand.get(key)
                            if old is not None and old[0] <= ng: continue
                            cand[key] = (ng, nseq, tuple(nrl))
            scored = []
            for key, (g, seq, rl) in cand.items():
                if key[1] == full and sum(1 for p in key[0] if p) == n:
                    out = []
                    while seq: seq, x = seq; out.append(x)
                    return g, out[::-1], key[0]
                f = g + lam * avgw * h(*key) + noise * rng.random() * avgw
                scored.append((f, g, key, seq, rl))
            scored.sort(key=lambda x: x[0])
            mc = max(bin(x[2][1]).count('1') for x in scored)
            if mc > bestcov: bestcov = mc; stall = 0
            else: stall += 1
            if stall > patience:
                sc2 = [x for x in scored if bin(x[2][1]).count('1') >= mc]
                if sc2: scored = sc2
            beamL = [(g, key, seq, rl) for f, g, key, seq, rl in scored[:width]]
            for g, key, seq, rl in beamL: closed[key] = g
            if DEBUG and step%5==0 and scored: 
                f,g,key,seq,rl=scored[0]; print(step, round(f,3), round(g,3), bin(key[1]).count('1'), sum(1 for p in key[0] if p), h(*key), [bin(p) for p in key[0]], [E[k] for k in range(len(E)) if not key[1]>>k&1])
        if DEBUG:
            f,g,key,seq,rl=scored[0]
            par,cov=key
            R,deps=inv_sets2(par,n)
            for i,q in enumerate(nodes): print(q, [b for b in range(n) if par[i]>>b&1], sorted(D[q]) and [v for v in ADJ[q] if v in idx])
            for k,(a,b) in enumerate(E):
                if not cov>>k&1: print('edge',a,b,[nodes[i] for i in range(m) if (R[a]^R[b])>>i&1], mst(R[a]^R[b]))
            print('deps',[[nodes[i] for i in range(m) if d>>i&1] for d in deps])
        return None
    return run
