import sys, time
from search2 import *
from try12 import sa, ring
n=12; E=E12
run = make_beam(E, ring, n)
for s in range(4):
    c,lay=sa(s)
    t0=time.time()
    r=run(lay,width=int(sys.argv[1]),lam=float(sys.argv[2]))
    print(s,c, len(r[1]) if r else None, r and round(r[0],4), round(time.time()-t0,1), flush=True)
