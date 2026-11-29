import math, random
from search import W, RO, SX, ADJ, bfs_dist
from search3 import inv_sets2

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
        r = 0
        if len(L) > 1:
            best = {j: Dc[L[0]][j] for j in L[1:]}
            while best:
                j = min(best, key=best.get); r += best.pop(j)
                for k in best:
                    if Dc[j][k] < best[k]: best[k] = Dc[j][k]
        mstc[S] = r
        return r
    sxc = [sxw*SX[q] for q in nodes]
    CC = (0, 0, 1, 1); TT = (0, 1, 0, 2)
    def apply(st, c, t):
        # st = [par(list), cov, R(list), deps(list), rl(list), g, seq]
        par, cov, R, deps, rl, g, seq = st
        pc = par[c]
        if pc == 0: return st
        wasz = par[t] == 0
        par = list(par); par[t] ^= pc
        bc = 1 << c; bt = 1 << t
        R = [r ^ bc if r & bt else r for r in R]
        deps = [d ^ bc if d & bt else d for d in deps]
        if par[t] == 0:
            nt = ~bt
            R = [r & nt for r in R]; deps = [d & nt for d in deps]
            deps = [d for d in deps if d]
        elif wasz:
            deps.append(bc | bt)
        k = eid.get(par[t]); newp = False
        if k is not None and not (cov >> k & 1):
            cov |= 1 << k; newp = True
        g = g + wmat[(c, t)] + sxc[c]*CC[rl[c]] + sxc[t]*TT[rl[t]]
        rl = list(rl); rl[c] = 1; rl[t] = 3 if newp else 2
        return [par, cov, R, deps, rl, g, (seq, (nodes[c], nodes[t], newp))]
    def h(st):
        par, cov, R, deps = st[0], st[1], st[2], st[3]
        tot = 0
        for k, (i, j) in enumerate(E):
            if not (cov >> k & 1): tot += mst(R[i] ^ R[j])
        for d in deps: tot += exw * mst(d)
        return tot
    def route(st, a, b):
        par, cov, R = st[0], st[1], st[2]
        S = R[a] ^ R[b]
        L = [i for i in range(m) if S >> i & 1]
        outs = []
        for variant in range(2):
            ops = []; pos = list(L)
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
            s2 = st
            for c, t in ops: s2 = apply(s2, c, t)
            outs.append(s2)
        return outs
    MACROS = [((0,1),), ((0,1),(0,1)), ((0,1),(1,0)), ((0,1),(1,0),(0,1))]
    def run(layout, width=100, lam=1.0, seed=0, noise=0.0, maxsteps=300, patience=8, prefix=()):
        rng = random.Random(seed)
        par0 = [0]*m
        for l, p in enumerate(layout): par0[idx[p]] = 1 << l
        R0 = [1 << idx[p] for p in layout]
        st0 = [par0, 0, R0, [], [0]*m, 0.0, ()]
        for (c, t) in prefix: st0 = apply(st0, idx[c], idx[t])
        bestcov = bin(st0[1]).count('1')
        beamL = [st0]; closed = {}; stall = 0
        for step in range(maxsteps):
            cand = {}
            def add(s2):
                key = (tuple(s2[0]), s2[1])
                old = cand.get(key)
                if old is not None and old[5] <= s2[5]: return
                cg = closed.get(key)
                if cg is not None and cg <= s2[5] + 1e-12: return
                cand[key] = s2
            for st in beamL:
                for (c0, t0, wgt) in dedges:
                    if st[0][c0] == 0: continue
                    for mac in MACROS:
                        s2 = st
                        for (x, y) in mac:
                            c, t = (c0, t0) if x == 0 else (t0, c0)
                            s2 = apply(s2, c, t)
                        if s2[0] == st[0] and s2[1] == st[1]: continue
                        add(s2)
                if stall >= patience:
                    for k, (a, b) in enumerate(E):
                        if not (st[1] >> k & 1):
                            for s2 in route(st, a, b): add(s2)
            scored = []
            for key, s2 in cand.items():
                if s2[1] == full and not s2[3]:
                    out = []; seq = s2[6]
                    while seq: seq, x = seq; out.append(x)
                    return s2[5], out[::-1], s2[0]
                f = s2[5] + lam * avgw * h(s2) + noise * rng.random() * avgw
                scored.append((f, s2))
            scored.sort(key=lambda x: x[0])
            mc = max(bin(x[1][1]).count('1') for x in scored)
            if mc > bestcov: bestcov = mc; stall = 0
            else: stall += 1
            if stall > patience:
                sc2 = [x for x in scored if bin(x[1][1]).count('1') >= mc]
                if sc2: scored = sc2
            beamL = [s2 for f, s2 in scored[:width]]
            for s2 in beamL: closed[(tuple(s2[0]), s2[1])] = s2[5]
        return None
    return run
