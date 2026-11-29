import math, sys, random
from collections import deque
from qiskit_ibm_runtime.fake_provider import FakeTorino
from esp_lib import esp, edge_list

def costs(t):
    nodes = range(t.num_qubits)
    c = {}
    for q in nodes:
        ro = t["measure"][(q,)].error or 0.0
        sx = t["sx"][(q,)].error or 0.0
        c[q] = -math.log(1 - min(ro, 0.999)) - 2 * math.log(1 - min(sx, 0.999))
    e = {}
    for (a, b) in edge_list(t):
        err = t["cz"][(a, b)].error
        if err is None or err >= 1.0:
            continue
        e[(a, b)] = e[(b, a)] = -math.log(1 - err)
    adj = {q: set() for q in nodes}
    for (a, b) in e:
        adj[a].add(b)
    # drop nodes whose readout is dead
    dead = {q for q in nodes if (t["measure"][(q,)].error or 0) >= 1.0}
    return c, e, adj, dead

def total(S, tree_edges, c):
    return sum(c[v] for v in S) + sum(w for (_, _, w) in tree_edges)

def grow(seed, n, c, e, adj, dead):
    S = {seed}; tree = []
    best = {}  # x -> (cost, parent)
    def refresh(u):
        for x in adj[u]:
            if x in S or x in dead: continue
            w = e[(u, x)]
            if x not in best or w < best[x][0]:
                best[x] = (w, u)
    refresh(seed)
    while len(S) < n:
        if not best: return None
        x = min(best, key=lambda x: c[x] + best[x][0])
        w, u = best.pop(x)
        S.add(x); tree.append((u, x, w))
        refresh(x)
    return S, tree

def improve(S, tree, n, c, e, adj, dead):
    # leaf-swap local search
    improved = True
    while improved:
        improved = False
        deg = {v: 0 for v in S}
        for (a, b, _) in tree: deg[a] += 1; deg[b] += 1
        leaves = [v for v in S if deg[v] == 1]
        base = total(S, tree, c)
        for L in leaves:
            # remove leaf L
            (ea,) = [(a, b, w) for (a, b, w) in tree if L in (a, b)]
            S2 = S - {L}; tree2 = [t_ for t_ in tree if L not in t_[:2]]
            cand = None
            for x in S2 and set().union(*[adj[u] for u in S2]) - S2:
                if x in dead or x == L and False: continue
                bw = None
                for u in adj[x]:
                    if u in S2:
                        if bw is None or e[(u, x)] < bw[0]: bw = (e[(u, x)], u)
                if bw is None: continue
                val = c[x] + bw[0]
                if cand is None or val < cand[0]: cand = (val, x, bw[1], bw[0])
            if cand is None: continue
            newtot = total(S2 | {cand[1]}, tree2 + [(cand[2], cand[1], cand[3])], c)
            if newtot < base - 1e-12:
                S = S2 | {cand[1]}; tree = tree2 + [(cand[2], cand[1], cand[3])]
                improved = True
                break
    return S, tree

def best_tree(n, t, seeds=None, rng_seed=0):
    c, e, adj, dead = costs(t)
    best = None
    for seed in (seeds if seeds is not None else range(t.num_qubits)):
        if seed in dead: continue
        g = grow(seed, n, c, e, adj, dead)
        if g is None: continue
        S, tree = improve(*g, n, c, e, adj, dead)
        tot = total(S, tree, c)
        if best is None or tot < best[0]:
            best = (tot, S, tree)
    return best

if __name__ == "__main__":
    t = FakeTorino().target
    for n in (64, 100):
        tot, S, tree = best_tree(n, t)
        print(n, "cost", round(tot, 4), "predicted ESP(approx)", round(math.exp(-tot), 4), "nodes", len(S), "edges", len(tree))
        sys.stdout.flush()
