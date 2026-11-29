import time
from drive import *
nodes=[29,30,31,32,33,36,37,48,49,50,51,52,18,47,56]
n=12;E=E12
run=make_beam(E,nodes,n)
c,lay=sa_layout(0,nodes,n,E,1.0)
print(lay)
import search3; search3.DEBUG=True
t0=time.time()
r=run(lay,width=100,lam=1.0,maxsteps=60)
print(r, time.time()-t0)
