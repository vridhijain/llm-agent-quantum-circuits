import sys, random, time, pickle
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from beam import *
n, E = 12, E12
rng = random.Random(int(sys.argv[1]))
regions = []
qc = transpile(textbook(n, E), FakeTorino(), optimization_level=3, seed_transpiler=5)
regions.append(sorted(set(qc.find_bit(q).index for ins in qc.data for q in ins.qubits)))
for _ in range(int(sys.argv[2])):
    regions.append(grow(rng.choice([12, 13, 14]), rng))
results = []
t0 = time.time()
for reg in regions:
    radj = {q: [r for r in NB[q] if r in set(reg)] for q in reg}
    setup_dist(reg, radj)
    inits = [rng.sample(reg, n) for _ in range(120)]
    res = beam_region(n, E, reg, inits, 400, 0.02, radj)
    for c, pos, ops in res[:3]:
        results.append((c, pos, ops))
results.sort(key=lambda r: r[0])
print('regions', len(regions), 'time', round(time.time() - t0, 1), 'cands', len(results), flush=True)
bestE = None
seen = set()
for c, pos, ops in results[:12]:
    ops = tuple(ops)
    if (pos, ops) in seen: continue
    seen.add((pos, ops))
    e, s, t = final_esp(ops, pos)
    print('approx', round(c, 4), 'cz', ops_cz(ops), 'ESP', round(e, 4), 'seed', s, flush=True)
    if bestE is None or e > bestE[0]:
        bestE = (e, s, ops, pos)
pickle.dump(bestE, open('/home/claude/scale/runs/haiku_qaoa/best12_%s.pkl' % sys.argv[1], 'wb'))
print('BEST', bestE[0], bestE[1], bestE[3])
