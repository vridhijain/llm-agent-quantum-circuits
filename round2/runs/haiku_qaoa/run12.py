import sys, random, time
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
from beam import *
rng = random.Random(7)
LAM = float(sys.argv[2])
n, E = 12, E12
t0 = time.time()
allres = []
for r in range(int(sys.argv[1])):
    K = rng.choice([12, 13, 14, 15, 16])
    reg = grow(K, rng)
    radj, redges, _ = region_graph(reg)
    setup_dist(reg, radj)
    inits = [rng.sample(reg, n) for _ in range(12)]
    res = beam_region(n, E, reg, inits, 300, LAM, radj)
    if res:
        allres.append((res[0][0], res[0][1], res[0][2], reg))
allres.sort(key=lambda r: r[0])
print('time', round(time.time() - t0, 1), 'n_regions', len(allres))
for c, pos, ops, reg in allres[:3]:
    ncz = sum({'zz': 2, 'swap': 3, 'zzswap': 3, 'move': 2}[o[0]] for o in ops)
    print('approx cost', round(c, 4), 'cz', ncz, 'ops', len(ops), 'final', pos)
import pickle
pickle.dump(allres[:20], open('/home/claude/scale/runs/haiku_qaoa/cand12.pkl', 'wb'))
