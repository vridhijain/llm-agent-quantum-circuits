import sys, time, pickle, math, random
from search3 import *
from buildc import forward
def sa_layout(seed, nodes, n, E, alpha, iters=30000):
    D = bfs_dist(nodes)
    rng = random.Random(seed)
    pool = nodes[:]; rng.shuffle(pool)
    lay = pool[:n]; free = pool[n:]
    def cost(lay):
        return sum(D[lay[i]][lay[j]]**2 for i,j in E) + alpha*sum(RO[q] for q in lay)/0.004
    c = cost(lay); T=3.0
    for it in range(iters):
        if free and rng.random()<0.3:
            i=rng.randrange(n); j=rng.randrange(len(free))
            lay[i],free[j]=free[j],lay[i]
            c2=cost(lay)
            if c2<=c or rng.random()<math.exp((c-c2)/T): c=c2
            else: lay[i],free[j]=free[j],lay[i]
        else:
            i,j = rng.sample(range(n),2)
            lay[i],lay[j]=lay[j],lay[i]
            c2=cost(lay)
            if c2<=c or rng.random()<math.exp((c-c2)/T): c=c2
            else: lay[i],lay[j]=lay[j],lay[i]
        T*=0.9997
    return c, lay
def evaluate(r, lay, nodes):
    from assemble import assemble
    qa=assemble(r[1],lay,r[2],nodes)
    tq=forward(r[1],lay,r[2],nodes)
    pa=esp(qa,lay); pt=esp(tq,lay)
    return (pa, qa) if pa>=pt else (pt, tq)
def drive(nodes, n, E, seeds, width, lams=(1.0,1.4), alphas=(1.0,), tag='x', verbose=True, exw=1.0):
    best=None
    run = make_beam(E, nodes, n, exw=exw)
    for alpha in alphas:
        for s in range(seeds):
            c,lay=sa_layout(s, nodes, n, E, alpha)
            for lam in lams:
                t0=time.time()
                r=run(lay,width=width,lam=lam)
                if not r:
                    if verbose: print('fail',alpha,s,lam,flush=True)
                    continue
                p,tq=evaluate(r,lay,nodes)
                if verbose: print(alpha,s,lam,len(r[1]),tq.count_ops().get('sx'),round(p,4),round(time.time()-t0,1),flush=True)
                if best is None or p>best[0]: best=(p,lay,r)
    pickle.dump((best,nodes),open('best_%s.pkl'%tag,'wb'))
    return best
if __name__=="__main__":
    from common import E12, E20
    n=int(sys.argv[1]); E={12:E12,20:E20}[n]
    nodes=[int(x) for x in sys.argv[2].split(',')]
    alphas=[float(x) for x in sys.argv[5].split(',')]
    b=drive(nodes,n,E,int(sys.argv[3]),int(sys.argv[4]),alphas=alphas,tag=sys.argv[6])
    print(b)
