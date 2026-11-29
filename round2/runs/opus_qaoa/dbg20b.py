import time, sys
from drive import sa_layout, evaluate
from common import E20
import search4
nodes=[29,30,31,32,33,36,37,46,47,48,49,50,51,52,55,56,65,66,67,68,69,28,18,45]
n=20;E=E20
run=search4.make_beam(E,nodes,n,sxw=2.0)
c,lay=sa_layout(int(sys.argv[4]) if len(sys.argv)>4 else 0,nodes,n,E,float(sys.argv[1]),iters=30000)
t0=time.time()
r=run(lay,width=int(sys.argv[2]),lam=float(sys.argv[3]),maxsteps=200)
print(r and len(r[1]), time.time()-t0)
if r:
    p,tq=evaluate(r,lay,nodes); print('ESP',p,tq.count_ops())
