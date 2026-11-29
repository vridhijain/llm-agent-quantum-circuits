import sys, time, pickle; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import numpy as np
from sxred import *
def greedy(ops,th,target,n,tries=4,log=True):
    c=Circ(n,ops)
    i=0
    while i<len(ops):
        if ops[i][0]!='sx': i+=1; continue
        nops=ops[:i]+ops[i+1:]
        # drop one rz param: merge rz before (i-1) and after (i+1) -> keep both, harmless
        c2=Circ(n,nops)
        best=(9,None)
        for t in range(tries):
            sc=[0.0,0.3,1.0,3.0][t%4]
            x0=th+np.random.default_rng(t).normal(0,sc,len(th)) if t else th.copy()
            r=so.minimize(c2.loss,x0,args=(target,),jac=True,method='L-BFGS-B',options={'maxiter':4000,'ftol':1e-16,'gtol':1e-13})
            if r.fun<best[0]: best=(r.fun,r.x)
            if best[0]<1e-11: break
        if best[0]<1e-10:
            ops=nops; th=best[1]
            if log: print('removed sx at',i,'remaining',sum(o[0]=='sx' for o in ops),best[0],flush=True)
        else: i+=1
    return ops,th
if __name__=='__main__':
    import importlib
    from h2_ref import target_state
    m=importlib.import_module('h2_hw_qaoa_cube')
    r=m.build(); qc=r['circuit']; outs=r['output_qubits']
    ops,th=from_native(qc,list(outs)); ops,th=normalize(ops,th)
    t0=time.time()
    ops,th=greedy(ops,th,target_state(),8)
    print('final sx',sum(o[0]=='sx' for o in ops),time.time()-t0)
    pickle.dump((ops,th,outs),open('h2_red.pkl','wb'))
