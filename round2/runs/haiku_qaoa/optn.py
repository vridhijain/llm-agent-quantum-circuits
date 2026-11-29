import sys, random, time, pickle
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from beam import *
import beam as _bm
MAXD_ = None
which, seed, nreg, kmin, kmax, ninit, B = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4]), int(sys.argv[5]), int(sys.argv[6]), int(sys.argv[7])
_bm.MAXD = int(__import__("os").environ.get("MAXD", "90"))
_bm.EAGER = __import__('os').environ.get('EAGER','0')=='1'
_bm.HREM = float(__import__("os").environ.get("HREM", "0"))
n, E = (12, E12) if which == '12' else (20, E20)
rng = random.Random(seed)
regions = []
for _ in range(nreg):
    regions.append(grow(rng.randint(kmin, kmax), rng))
results = []
t0 = time.time()
for reg in regions:
    radj = {q: [r for r in NB[q] if r in set(reg)] for q in reg}
    setup_dist(reg, radj)
    inits = [rng.sample(reg, n) for _ in range(ninit)]
    res = beam_region(n, E, reg, inits, B, 0.02, radj)
    for c, pos, ops in res[:2]:
        results.append((c, pos, tuple(ops)))
    print('region', len(reg), 'best', round(res[0][0], 4) if res else None, 'elapsed', round(time.time() - t0, 1), flush=True)
results.sort(key=lambda r: r[0])
bestE = None
seen = set()
for c, pos, ops in results[:8]:
    if (pos, ops) in seen: continue
    seen.add((pos, ops))
    e, s, t = final_esp(list(ops), pos)
    print('approx', round(c, 4), 'cz', ops_cz(ops), 'ESP', round(e, 4), 'seed', s, flush=True)
    if bestE is None or e > bestE[0]:
        bestE = (e, s, ops, pos)
pickle.dump(bestE, open('/home/claude/scale/runs/haiku_qaoa/best%s_%d.pkl' % (which, seed), 'wb'))
print('BEST', bestE[0], bestE[1], bestE[3], flush=True)
