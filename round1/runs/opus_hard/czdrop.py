import sys, time, pickle; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import numpy as np, scipy.optimize as so
from sxred import *
def skeleton(n,czs):
    ops=[]
    def blk(q): ops.extend([('rz',q),('sx',q),('rz',q),('sx',q),('rz',q)])
    for q in range(n): blk(q)
    for a,b in czs:
        ops.append(('cz',a,b)); blk(a); blk(b)
    return ops
def fit(n,czs,target,tries=6,seed=0):
    ops=skeleton(n,czs); c=Circ(n,ops); npar=c.nparams()
    rng=np.random.default_rng(seed); best=(9,None)
    for t in range(tries):
        r=so.minimize(c.loss,rng.uniform(-np.pi,np.pi,npar),args=(target,),jac=True,method='L-BFGS-B',options={'maxiter':5000,'ftol':1e-16,'gtol':1e-12})
        if r.fun<best[0]: best=(r.fun,r.x)
        if best[0]<1e-10: break
    return best,ops
if __name__=='__main__':
    from h2_ref import target_state
    ops,th,outs=pickle.load(open('h2_red.pkl','rb'))
    czs=[o[1:] for o in ops if o[0]=='cz']
    t=target_state()
    t0=time.time(); (L,x),_=fit(8,czs,t,tries=3); print('full18',L,time.time()-t0,flush=True)
    res=[]
    for i in range(len(czs)):
        (L,x),_=fit(8,czs[:i]+czs[i+1:],t,tries=4,seed=i)
        print('drop',i,czs[i],'F=',1-L,flush=True)
