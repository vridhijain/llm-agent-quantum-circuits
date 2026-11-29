import math, random, sys
from qiskit_ibm_runtime.fake_provider import FakeTorino
from design import best_tree, costs, total

def anneal(S, tree, c, e, adj, dead, iters, rng):
    cur = total(S, tree, c); best = (cur, set(S), list(tree))
    T0 = 0.02
    for it in range(iters):
        T = T0 * (1 - it / iters) + 1e-6
        deg = {v: 0 for v in S}
        for a, b, _ in tree: deg[a] += 1; deg[b] += 1
        leaves = [v for v in S if deg[v] == 1]
        L = rng.choice(leaves)
        S2 = S - {L}; tree2 = [x for x in tree if L not in x[:2]]
        front = [x for u in S2 for x in adj[u] if x not in S2 and x not in dead and x != L]
        if not front: continue
        X = rng.choice(front)
        bw = min(((e[(u, X)], u) for u in adj[X] if u in S2), default=None)
        if bw is None: continue
        S3 = S2 | {X}; tree3 = tree2 + [(bw[1], X, bw[0])]
        new = total(S3, tree3, c)
        if new < cur or rng.random() < math.exp(-(new - cur) / T):
            S, tree, cur = S3, tree3, new
            if cur < best[0]: best = (cur, set(S), list(tree))
    return best

if __name__ == "__main__":
    t = FakeTorino().target
    c, e, adj, dead = costs(t)
    for n in (64, 100):
        base = best_tree(n, t)
        rng = random.Random(1)
        bestres = (base[0], base[1], base[2])
        for trial in range(3):
            res = anneal(set(base[1]), list(base[2]), c, e, adj, dead, 40000, rng)
            if res[0] < bestres[0]:
                bestres = (res[0], res[1], res[2])
        print(n, "greedy cost", round(base[0], 4), "anneal best", round(bestres[0], 4),
              "ESP approx", round(math.exp(-bestres[0]), 4)); sys.stdout.flush()
