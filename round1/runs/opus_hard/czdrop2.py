import sys, time, pickle; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import numpy as np, scipy.optimize as so
from sxred import *
from h2_ref import target_state
ops,th,outs=pickle.load(open('h2_red.pkl','rb'))
t=target_state()
czi=[i for i,o in enumerate(ops) if o[0]=='cz']
for j,i in enumerate(czi):
    a,b=ops[i][1:]
    blk=lambda q:[('rz',q),('sx',q),('rz',q),('sx',q),('rz',q)]
    nops=ops[:i]+blk(a)+blk(b)+ops[i+1:]
    k=sum(1 for o in ops[:i] if o[0]=='rz')
    nth=np.concatenate([th[:k],[0,np.pi,np.pi,0,np.pi,np.pi],th[k:]])
    c=Circ(8,nops)
    best=9
    for tr in range(4):
        x0=nth+np.random.default_rng(tr).normal(0,[0,0.1,0.5,1.0][tr],len(nth))
        r=so.minimize(c.loss,x0,args=(t,),jac=True,method='L-BFGS-B',options={'maxiter':5000,'ftol':1e-16,'gtol':1e-12})
        best=min(best,r.fun)
    print('drop',j,(a,b),'F=',1-best,flush=True)
