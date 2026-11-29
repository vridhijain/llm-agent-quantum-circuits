import sys, random, time, json
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
import warnings; warnings.filterwarnings("ignore")
from util import *
from logic import *
from qiskit import transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
backend = FakeTorino()
t_ = target()
E = edges_undirected()
adj = {q: set() for q in range(133)}
for a, b in E:
    adj[a].add(b); adj[b].add(a)
psi = qaoa_psi()
qc8 = qaoa8()
seed = int(sys.argv[1]); iters = int(sys.argv[2])
rng = random.Random(seed)
def run(L, s):
    t = transpile(qc8, backend=backend, optimization_level=3, seed_transpiler=s,
                  initial_layout=L, basis_gates=["cz","rz","sx","x","id"])
    outs = [t.layout.final_index_layout()[i] for i in range(8)]
    e = esp(t, outs)
    return e, t, outs
def ball_layout():
    c = rng.randrange(133)
    S = [c]; frontier = [c]
    while len(S) < 8:
        cand = sorted({n for q in S for n in adj[q] if n not in S})
        S.append(rng.choice(cand))
    rng.shuffle(S)
    return S
best = (-1, None, None)
for restart in range(max(1, iters // 40)):
    L = ball_layout()
    cur = -1
    try:
        cur, _, _ = run(L, 0)
    except Exception:
        cur = -1
    for it in range(40):
        L2 = list(L)
        r = rng.random()
        if r < 0.5:
            i, j = rng.sample(range(8), 2); L2[i], L2[j] = L2[j], L2[i]
        else:
            i = rng.randrange(8)
            cand = sorted({n for q in L2 for n in adj[q] if n not in L2})
            L2[i] = rng.choice(cand)
        try:
            e, t, outs = run(L2, rng.randrange(3))
        except Exception:
            continue
        if e >= cur:
            L, cur = L2, e
            if e > best[0]:
                best = (e, list(L2), outs)
                print("best", round(e, 4), L2, flush=True)
print("FINAL", best[0], best[1], flush=True)
