import sys, math, random
from search import *
k=int(sys.argv[1]); best=None
for seed in range(4):
    r = solve(k, 40000, 5, seed)
    print(seed, math.exp(-r[0]), flush=True)
    if best is None or r[0]<best[0]: best=r
print("BEST", math.exp(-best[0])); print(sorted(best[1]))
