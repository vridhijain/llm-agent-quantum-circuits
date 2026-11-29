"""Reduce sx count of a native circuit on few wires by deleting sx gates and re-optimising all rz angles."""
import numpy as np, scipy.optimize as so
SX=np.array([[1+1j,1-1j],[1-1j,1+1j]])/2
class Circ:
    def __init__(s,n,ops):
        s.n=n; s.ops=ops  # ops: ('rz',q) ('sx',q) ('x',q) ('cz',a,b)
        idx=np.arange(2**n); s.bit=[((idx>>q)&1) for q in range(n)]
        s.zs=[1-2*b for b in s.bit]
    def nparams(s): return sum(1 for o in s.ops if o[0]=='rz')
    def apply1(s,psi,U,q):
        n=s.n; psi=psi.reshape([2]*n); ax=n-1-q
        return np.moveaxis(np.tensordot(U,psi,axes=([1],[ax])),0,ax).reshape(-1)
    def amp_grad(s,th,target):
        n=s.n; psi=np.zeros(2**n,complex); psi[0]=1
        states=[]; k=0
        for o in s.ops:
            if o[0]=='rz': psi=psi*np.exp(-0.5j*th[k]*s.zs[o[1]]); k+=1
            elif o[0]=='sx': psi=s.apply1(psi,SX,o[1])
            elif o[0]=='x': psi=s.apply1(psi,np.array([[0,1],[1,0]]),o[1])
            else: psi=psi*np.where(s.bit[o[1]]&s.bit[o[2]],-1,1)
            states.append(psi)
        a=np.vdot(target,psi)
        phi=target.copy(); g=np.zeros(len(th),complex); k=len(th)
        for i in range(len(s.ops)-1,-1,-1):
            o=s.ops[i]; ps=states[i]
            if o[0]=='rz':
                k-=1; g[k]=np.vdot(phi,-0.5j*s.zs[o[1]]*ps)
                phi=phi*np.exp(0.5j*th[k]*s.zs[o[1]])
            elif o[0]=='sx': phi=s.apply1(phi,SX.conj().T,o[1])
            elif o[0]=='x': phi=s.apply1(phi,np.array([[0,1],[1,0]]),o[1])
            else: phi=phi*np.where(s.bit[o[1]]&s.bit[o[2]],-1,1)
        return a,g
    def loss(s,th,target):
        a,g=s.amp_grad(th,target)
        F=abs(a)**2
        dF=2*np.real(np.conj(a)*g)
        return 1-F,-dF

def from_native(qc,wires):
    idx={p:i for i,p in enumerate(wires)}; ops=[]; th=[]
    for ins in qc.data:
        nm=ins.operation.name; qs=[idx[qc.find_bit(q).index] for q in ins.qubits]
        if nm=='rz': ops.append(('rz',qs[0])); th.append(float(ins.operation.params[0]))
        elif nm in('sx','x'): ops.append((nm,qs[0]))
        elif nm=='cz': ops.append(('cz',qs[0],qs[1]))
    return ops,np.array(th)
def normalize(ops,th):
    """insert rz around every sx so every 1q slot is parametrised; merge consecutive rz"""
    out=[];tt=[]
    last={}  # wire -> index in out of last rz if directly preceding
    for o,(k) in zip(ops,range(len(ops))):
        pass
    i=0; ti=0
    res=[];rt=[]
    pending={}
    n=max(max(o[1:]) for o in ops)+1
    for o in ops:
        if o[0]=='rz':
            pending[o[1]]=pending.get(o[1],0)+th[ti]; ti+=1
        elif o[0] in ('sx','x'):
            q=o[1]; res.append(('rz',q)); rt.append(pending.pop(q,0.0)); res.append(o)
        else:
            for q in o[1:]:
                res.append(('rz',q)); rt.append(pending.pop(q,0.0))
            res.append(o)
    for q in range(n):
        res.append(('rz',q)); rt.append(pending.pop(q,0.0))
    return res,np.array(rt)
def optimize(c,th0,target,tries=3,seed=0,scale=0.0):
    rng=np.random.default_rng(seed); best=(9,None)
    for t in range(tries):
        x0=th0+ (rng.normal(0,scale,len(th0)) if t>0 or scale>0 else 0)
        if t>0 and scale==0: x0=rng.uniform(-np.pi,np.pi,len(th0))
        r=so.minimize(c.loss,x0,args=(target,),jac=True,method='L-BFGS-B',options={'maxiter':3000,'ftol':1e-15,'gtol':1e-12})
        if r.fun<best[0]: best=(r.fun,r.x)
        if best[0]<1e-10: break
    return best
