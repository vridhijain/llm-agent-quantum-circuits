import numpy as np, scipy.optimize as so
SX=np.array([[1+1j,1-1j],[1-1j,1+1j]])/2
def rz(a): return np.array([[np.exp(-0.5j*a),0],[0,np.exp(0.5j*a)]])
def block(params,b):
    U=rz(params[0])
    for k in range(b): U=rz(params[k+1])@SX@U
    return U
class Skeleton:
    def __init__(s,n,czs):
        s.n=n; s.czs=czs
        # blocks: per qubit, list of block ids in time order
        s.blocks=[]  # (qubit, position index in op list)
        s.ops=[]     # sequence: ('b',blockid) or ('cz',a,b)
        for q in range(n): s.ops.append(('b',len(s.blocks))); s.blocks.append(q)
        for a,b in czs:
            s.ops.append(('cz',a,b))
            for q in (a,b): s.ops.append(('b',len(s.blocks))); s.blocks.append(q)
        idx=np.arange(2**n)
        s.diag={}
        for a,b in czs: s.diag[(a,b)]=np.where(((idx>>a)&1)&((idx>>b)&1),-1,1)
    def merged(s):
        # blocks that are consecutive on same qubit are redundant; keep all (cheap)
        pass
    def state(s,params,budget):
        n=s.n; psi=np.zeros([2]*n,complex); psi[(0,)*n]=1
        off=0; offs=[]
        for bi in range(len(s.blocks)): offs.append(off); off+=budget[bi]+1
        for op in s.ops:
            if op[0]=='b':
                bi=op[1]; q=s.blocks[bi]; b=budget[bi]
                if b==0: continue  # leading rz irrelevant for metric? keep rz only matters before sx
                U=block(params[offs[bi]:offs[bi]+b+1],b)
                ax=n-1-q
                psi=np.moveaxis(np.tensordot(U,psi,axes=([1],[ax])),0,ax)
            else:
                psi=(psi.reshape(-1)*s.diag[(op[1],op[2])]).reshape([2]*n)
        return psi.reshape(-1), off
def optimize(sk,budget,metric,tries=10,seed=0,tol=1e-10):
    rng=np.random.default_rng(seed)
    _,npar=sk.state(np.zeros(1000),budget)
    f=lambda p: 1-metric(sk.state(p,budget)[0])
    best=(1,None)
    for t in range(tries):
        p0=rng.uniform(-np.pi,np.pi,npar)
        r=so.minimize(f,p0,method='BFGS',options={'gtol':1e-9})
        if r.fun<best[0]: best=(r.fun,r.x)
        if best[0]<tol: break
    return best
