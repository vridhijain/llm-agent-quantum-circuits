import random, math, sys
from common import E12, E20
def cyc(n,E,seed,iters=200000):
    rng=random.Random(seed)
    perm=list(range(n)); rng.shuffle(perm)
    pos={v:i for i,v in enumerate(perm)}
    def cost():
        c=0
        for a,b in E:
            d=abs(pos[a]-pos[b]); d=min(d,n-d); c+=(d-1)**2
        return c
    c=cost(); T=5
    for it in range(iters):
        i,j=rng.sample(range(n),2)
        a,b=perm[i],perm[j]; perm[i],perm[j]=b,a; pos[a],pos[b]=j,i
        c2=cost()
        if c2<=c or rng.random()<math.exp((c-c2)/T): c=c2
        else: perm[i],perm[j]=a,b; pos[a],pos[b]=i,j
        T*=0.99997
    ds=sorted(min(abs(pos[a]-pos[b]),n-abs(pos[a]-pos[b])) for a,b in E)
    return c,perm,ds
n=int(sys.argv[1]); E={12:E12,20:E20}[n]
for s in range(4): print(cyc(n,E,s))
