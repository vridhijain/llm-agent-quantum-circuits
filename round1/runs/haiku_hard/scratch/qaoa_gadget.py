import sys, math, random
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
import warnings; warnings.filterwarnings("ignore")
from util import *
from logic import EDGES
E = edges_undirected()
adj = {q: set() for q in range(133)}
for a, b in E:
    adj[a].add(b); adj[b].add(a)
def c(a, b):
    e = min(cz_err(a, b), 0.999999)
    return -math.log(1 - e)
csx = {q: -math.log(1 - sx_err(q)) for q in range(133)}
cro = {q: -math.log(1 - ro_err(q)) for q in range(133)}
PEN = 60.0
def edge_option(P, i, j):
    """returns (cost, ancilla or None) for logical edge (i,j) with placement P (list of phys)."""
    pi, pj = P[i], P[j]
    best = (PEN, None)
    if pj in adj[pi]:
        best = (2 * c(pi, pj), None)
    occupied = set(P)
    for a in adj[pi] & adj[pj]:
        if a in occupied:
            continue
        cost = 2 * (c(pi, a) + c(pj, a))
        if cost < best[0]:
            best = (cost, a)
    return best
def total(P):
    s = 0.0
    for q in P:
        s += 3 * csx[q] + cro[q]
    for i, j in EDGES:
        s += edge_option(P, i, j)[0]
    return s
def rand_connected(rng):
    c0 = rng.randrange(133)
    S = [c0]
    while len(S) < 8:
        cand = sorted({n for q in S for n in adj[q] if n not in S})
        S.append(rng.choice(cand))
    return S
if __name__ == "__main__":
    seed = int(sys.argv[1]); steps = int(sys.argv[2])
    rng = random.Random(seed)
    best = (1e18, None)
    for restart in range(int(sys.argv[3])):
        P = rand_connected(rng)
        cur = total(P)
        T = 1.0
        for it in range(steps):
            T = max(1e-3, 1.0 * (1 - it / steps))
            k = rng.randrange(8)
            occupied = set(P)
            cand = sorted({n for q in P for n in adj[q] if n not in occupied})
            if rng.random() < 0.3:
                cand = list(range(133))
                cand = [x for x in cand if x not in occupied]
            newq = rng.choice(cand)
            P2 = list(P); P2[k] = newq
            c2 = total(P2)
            if c2 < cur or rng.random() < math.exp(-(c2 - cur) / T):
                P, cur = P2, c2
                if cur < best[0]:
                    best = (cur, list(P))
    print("BEST", round(best[0], 4), best[1], "esp_est", round(math.exp(-best[0]), 4), flush=True)
