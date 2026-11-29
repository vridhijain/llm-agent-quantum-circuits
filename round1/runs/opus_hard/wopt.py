import numpy as np, sys
from sxopt import *
n=int(sys.argv[1])
czs=[(1,0)]
for i in range(1,n-1): czs+= [(i,i+1),(i+1,i)]
sk=Skeleton(n,czs)
ws=[1<<k for k in range(n)]
def metric(psi): return np.sum(np.abs(psi[ws]))**2/n
budget=[2]*len(sk.blocks)
# initial blocks: 1 sx enough
f,x=optimize(sk,budget,metric)
print('full',f,sum(budget))
# greedy reduce
order=list(range(len(budget)))
changed=True
while changed:
    changed=False
    for bi in order:
        if budget[bi]==0: continue
        nb=list(budget); nb[bi]-=1
        f,x=optimize(sk,nb,metric,tries=6)
        if f<1e-9:
            budget=nb; changed=True; print('reduced',bi,sk.blocks[bi],sum(budget),f,flush=True)
print(budget,sum(budget))
