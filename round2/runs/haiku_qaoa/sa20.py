import sys, random, math, time, pickle
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from common import *
from qiskit import transpile
n, E = 20, E20
rng = random.Random(int(sys.argv[1]))
STEPS = int(sys.argv[2])
NBR = {q: set() for q in range(133)}
for a, b in COUPLING:
    NBR[a].add(b); NBR[b].add(a)

def evaluate(layout, seed=0):
    qc = transpile(textbook(n, E), FakeTorino(), initial_layout=list(layout), optimization_level=3, seed_transpiler=seed)
    touched = set(qc.find_bit(q).index for ins in qc.data for q in ins.qubits)
    if len(touched) > 24:
        return 0.0, None
    fl = qc.layout.final_index_layout()[:n]
    return esp(qc, fl), (fl, qc)

# start from O3 layout
qc0 = transpile(textbook(n, E), FakeTorino(), optimization_level=3, seed_transpiler=0)
cur = [qc0.layout.initial_index_layout()[i] for i in range(n)]
cur_e, cur_info = evaluate(cur)
best = (cur_e, list(cur), cur_info)
print('start', round(cur_e, 4), flush=True)
t0 = time.time()
T0 = 0.01
for step in range(STEPS):
    T = T0 * (1 - step / STEPS) + 1e-5
    used = set(cur)
    new = list(cur)
    i = rng.randrange(n)
    # neighbor of some used qubit, not used
    pivot = rng.choice(cur)
    cand = [q for q in NBR[pivot] | NBR[rng.choice(cur)] if q not in used]
    if not cand:
        continue
    new[i] = rng.choice(cand)
    e, info = evaluate(new)
    if e <= 0:
        continue
    if e >= cur_e or rng.random() < math.exp((e - cur_e) / T / max(cur_e, 1e-6) * 10):
        cur, cur_e = new, e
        if e > best[0]:
            best = (e, list(new), info)
            print('step', step, 'best', round(e, 4), round(time.time() - t0, 1), flush=True)
print('final best', round(best[0], 4), 'time', round(time.time() - t0, 1), flush=True)
pickle.dump((best[0], best[1]), open('/home/claude/scale/runs/haiku_qaoa/sa20_%s.pkl' % sys.argv[1], 'wb'))
