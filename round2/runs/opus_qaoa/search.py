import math, random, collections, itertools
import numpy as np
from common import *

def chip():
    t = backend().target
    w = {}
    for (a, b) in t['cz'].keys():
        e = t['cz'][(a, b)].error
        if e < 0.5: w[(a, b)] = -math.log(1 - e)
    ro = {q: -math.log(1 - t['measure'][(q,)].error) for q in range(133)}
    sx = {q: -math.log(1 - t['sx'][(q,)].error) for q in range(133)}
    return w, ro, sx

W, RO, SX = chip()
ADJ = collections.defaultdict(set)
for (a, b) in W: ADJ[a].add(b)

def bfs_dist(nodes):
    nodes = set(nodes)
    D = {}
    for s in nodes:
        d = {s: 0}; q = [s]
        for u in q:
            for v in ADJ[u]:
                if v in nodes and v not in d:
                    d[v] = d[u] + 1; q.append(v)
        D[s] = d
    return D

def beam(layout, E, nodes, width=200, lam=1.0, dw=None, seed=0, maxsteps=200, noise=0.0):
    """layout: logical->physical. nodes: physical wires used (all data, no ancilla)."""
    rng = random.Random(seed)
    nodes = list(nodes)
    idx = {q: k for k, q in enumerate(nodes)}
    m = len(nodes)
    D = bfs_dist(nodes)
    Dm = [[D[nodes[i]].get(nodes[j], 99) for j in range(m)] for i in range(m)]
    if dw is None: dw = lambda d: 2*d - 1
    dcost = [[dw(Dm[i][j]) for j in range(m)] for i in range(m)]
    dedges = [(idx[a], idx[b], W[(a, b)]) for (a, b) in W if a in idx and b in idx]
    avgw = sum(x[2] for x in dedges) / len(dedges)
    emask = [(1 << i) | (1 << j) for i, j in E]
    eid = {e: k for k, e in enumerate(emask)}
    par0 = [0]*m
    for l, p in enumerate(layout): par0[idx[p]] = 1 << l
    full = (1 << len(E)) - 1
    def h(par, cov):
        pos = {}
        for i, p in enumerate(par): pos.setdefault(p, []).append(i)
        tot = 0
        for k, e in enumerate(emask):
            if cov >> k & 1: continue
            best = 6
            for i, p in enumerate(par):
                js = pos.get(p ^ e)
                if js:
                    for j in js:
                        c = dcost[i][j]
                        if c < best: best = c
            tot += best
        return tot
    start = (tuple(par0), 0)
    beamL = [(0.0, start, [])]
    for step in range(maxsteps):
        cand = {}
        for g, (par, cov), seq in beamL:
            for (c, t, wgt) in dedges:
                np_ = list(par); np_[t] ^= par[c]
                ncov = cov
                k = eid.get(np_[t])
                newp = False
                if k is not None and not (cov >> k & 1):
                    ncov |= 1 << k; newp = True
                key = (tuple(np_), ncov)
                ng = g + wgt
                if key in cand and cand[key][0] <= ng: continue
                cand[key] = (ng, seq + [(nodes[c], nodes[t], newp)])
        scored = []
        for key, (g, seq) in cand.items():
            if key[1] == full:
                return g, seq
            f = g + lam * avgw * h(*key) + noise * rng.random() * avgw
            scored.append((f, g, key, seq))
        scored.sort(key=lambda x: x[0])
        beamL = [(g, key, seq) for f, g, key, seq in scored[:width]]
    return None
