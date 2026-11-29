import numpy as np, scipy.optimize as so, sys, itertools
def u3(t,p,l):
    c,s=np.cos(t/2),np.sin(t/2)
    return np.array([[c,-np.exp(1j*l)*s],[np.exp(1j*p)*s,np.exp(1j*(p+l))*c]])
def apply1(psi,U,q,n):
    psi=psi.reshape([2]*n); psi=np.moveaxis(psi,n-1-q,0)
    psi=np.tensordot(U,psi,axes=1); return np.moveaxis(psi,0,n-1-q).reshape(-1)
def czdiag(a,b,n):
    idx=np.arange(2**n); return np.where(((idx>>a)&1)&((idx>>b)&1),-1,1)
def run(params,n,czs,diags):
    psi=np.zeros(2**n,complex); psi[0]=1
    k=0
    for q in range(n):
        psi=apply1(psi,u3(*params[k:k+3]),q,n); k+=3
    for (a,b),d in zip(czs,diags):
        psi=psi*d
        for q in (a,b):
            psi=apply1(psi,u3(*params[k:k+3]),q,n); k+=3
    return psi
def best_fid(n,czs,target,tries=20,seed=0):
    rng=np.random.default_rng(seed)
    diags=[czdiag(a,b,n) for a,b in czs]
    f=lambda p: 1-abs(np.vdot(target,run(p,n,czs,diags)))**2
    best=1
    for _ in range(tries):
        p0=rng.uniform(0,2*np.pi,3*(n+2*len(czs)))
        r=so.minimize(f,p0,method='BFGS')
        best=min(best,r.fun)
        if best<1e-9: break
    return 1-best
def W(n):
    v=np.zeros(2**n,complex)
    for i in range(n): v[1<<i]=1
    return v/np.linalg.norm(v)
if __name__=='__main__':
    n=int(sys.argv[1]); k=int(sys.argv[2])
    edges=[(i,i+1) for i in range(n-1)]
    best=0
    for seq in itertools.product(edges,repeat=k):
        if set(seq)!=set(edges): continue
        fv=best_fid(n,list(seq),W(n),tries=6)
        if fv>best: best=fv; print(seq,fv,flush=True)
        if fv>0.99999: break
    print('best',best)
