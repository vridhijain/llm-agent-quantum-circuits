import math, random, sys
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
import networkx as nx

E = edges_undirected()
G = nx.Graph()
G.add_edges_from(E)
ce = {}
for (a, b) in E:
    e = cz_err(a, b)
    ce[(a, b)] = -math.log(1 - e) if e is not None and e < 1 else 1e9
c_sx = {q: -math.log(1 - sx_err(q)) for q in range(133)}
c_ro = {q: -math.log(1 - ro_err(q)) for q in range(133)}
N = 16

def cost(S):
    H = G.subgraph(S)
    if not nx.is_connected(H):
        return 1e18
    T = nx.minimum_spanning_tree(H, weight=None, algorithm="kruskal",
        ignore_nan=True) if False else None
    for u, v in H.edges():
        H[u][v]["w"] = ce[(min(u, v), max(u, v))]
    T = nx.minimum_spanning_tree(H, weight="w")
    cz_c = sum(d["w"] for _, _, d in T.edges(data=True))
    sx_total = 2 * sum(c_sx[q] for q in S) - max(c_sx[q] for q in S)
    ro = sum(c_ro[q] for q in S)
    return cz_c + sx_total + ro

def neighbors(S):
    out = set()
    for q in S:
        for n in G.neighbors(q):
            if n not in S:
                out.add(n)
    return out

best_overall = (1e18, None)
random.seed(int(sys.argv[1]) if len(sys.argv) > 1 else 1)
nodes = list(G.nodes())
for restart in range(60):
    # random connected seed by BFS growth from a random node
    start = random.choice(nodes)
    S = {start}
    while len(S) < N:
        S.add(random.choice(sorted(neighbors(S))))
    cur = cost(S)
    T0 = 0.3
    for it in range(4000):
        temp = T0 * (1 - it / 4000) + 1e-4
        q_out = random.choice(sorted(S))
        cand_in = sorted(neighbors(S - {q_out}))
        if not cand_in:
            continue
        q_in = random.choice(cand_in)
        S2 = (S - {q_out}) | {q_in}
        c2 = cost(S2)
        if c2 < cur or random.random() < math.exp(-(c2 - cur) / temp):
            S, cur = S2, c2
            if cur < best_overall[0]:
                best_overall = (cur, frozenset(S))
print("best cost", best_overall[0], "esp_est", math.exp(-best_overall[0]))
print("set", sorted(best_overall[1]))
