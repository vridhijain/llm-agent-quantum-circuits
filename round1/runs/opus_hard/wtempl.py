import numpy as np, sys, time
from sxopt import *
def make(n,q1init=2,q1after10=1,q1mid=(2,1)):
    czs=[(1,0)]
    for i in range(1,n-1): czs+= [(i,i+1),(i+1,i)]
    sk=Skeleton(n,czs)
    B={}
    B[(0,'init')]=1; B[(1,'init')]=q1init
    for q in range(2,n): B[(q,'init')]=1
    budget=[B[(q,'init')] for q in range(n)]
    for k,(a,b) in enumerate(czs):
        for q in (a,b):
            if k==0: budget.append(1 if q==0 else q1after10); continue
            # identify role
            if (a,b)==(q,q+1): v=2  # q is control of CRy to next
            elif (a,b)==(q+1,q): v=1  # q target of CNOT from next
            elif (a,b)==(q-1,q): v=1  # q is CRy target
            elif (a,b)==(q,q-1): v=0 if q<n-1 else 1
            budget.append(v)
    if n>2:
        # q1 special mid values
        pass
    return sk,budget
n=int(sys.argv[1])
sk,budget=make(n)
ws=[1<<k for k in range(n)]
metric=lambda psi: np.sum(np.abs(psi[ws]))**2/n
t=time.time()
f,x=optimize(sk,budget,metric,tries=int(sys.argv[2]) if len(sys.argv)>2 else 5)
print(n,sum(budget),f,time.time()-t)
np.save(f'wx{n}.npy',x); 
