import math, random, heapq
from qiskit_ibm_runtime.fake_provider import FakeTorino
T = FakeTorino().target
N = 133
L = lambda e: -math.log(1 - e)
ro = [L(T['measure'][(q,)].error) for q in range(N)]
sx = [L(T['sx'][(q,)].error) for q in range(N)]
adj = {q: {} for q in range(N)}
for (a, b), v in T['cz'].items():
    if v.error is not None and v.error < 0.5:
        w = L(v.error)
        adj[a][b] = min(w, adj[a].get(b, 9e9))
nw = [ro[q] + 2 * sx[q] for q in range(N)]

def mst_cost(S):
    S = set(S); start = next(iter(S)); seen = {start}; cost = 0.0
    h = [(w, start, b) for b, w in adj[start].items() if b in S]; heapq.heapify(h); edges = []
    while h and len(seen) < len(S):
        w, a, b = heapq.heappop(h)
        if b in seen: continue
        seen.add(b); cost += w; edges.append((a, b))
        for c, w2 in adj[b].items():
            if c in S and c not in seen: heapq.heappush(h, (w2, b, c))
    if len(seen) < len(S): return None, None
    root_bonus = max(sx[q] for q in S)  # root uses 1 sx
    return cost + sum(nw[q] for q in S) - root_bonus, edges

def greedy(seed, k):
    S = {seed}
    while len(S) < k:
        best = None
        for a in S:
            for b, w in adj[a].items():
                if b not in S:
                    c = w + nw[b]
                    if best is None or c < best[0]: best = (c, b)
        S.add(best[1])
    return S

def anneal(S, k, iters, rng, T0=0.01):
    cur, _ = mst_cost(S); best = (cur, set(S)); S = set(S)
    for it in range(iters):
        temp = T0 * (1 - it / iters) + 1e-6
        out = rng.choice(list(S))
        bnd = [b for a in S for b in adj[a] if b not in S]
        inn = rng.choice(bnd)
        S2 = (S - {out}) | {inn}
        c, _ = mst_cost(S2)
        if c is None: continue
        if c < cur or rng.random() < math.exp((cur - c) / temp):
            S, cur = S2, c
            if c < best[0]: best = (c, set(S))
    return best

def solve(k, iters=4000, restarts=6, seed=0):
    rng = random.Random(seed)
    starts = sorted(((mst_cost(greedy(s, k))[0], s) for s in range(N) if adj[s]), key=lambda x: x[0])
    best = None
    for c0, s in starts[:restarts]:
        r = anneal(greedy(s, k), k, iters, rng)
        if best is None or r[0] < best[0]: best = r
    return best

if __name__ == '__main__':
    import sys, time
    k = int(sys.argv[1]); t = time.time()
    c, S = solve(k, int(sys.argv[2]), int(sys.argv[3]))
    print(k, math.exp(-c), time.time() - t)
    print(sorted(S))
