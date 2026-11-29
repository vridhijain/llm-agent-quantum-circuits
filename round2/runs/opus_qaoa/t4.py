import sys, time, pickle
from search2 import *
from buildc import forward
n=12; E=E12
ring=[int(x) for x in sys.argv[1].split(',')]
D = bfs_dist(ring)
def lcost(lay): return sum(D[lay[i]][lay[j]]**2 for i,j in E)
def sa(seed, nodes):
    rng = random.Random(seed)
    lay = nodes[:]; rng.shuffle(lay); lay=lay[:n]
    c = lcost(lay); T=3.0
    for it in range(20000):
        i,j = rng.sample(range(n),2)
        lay[i],lay[j]=lay[j],lay[i]
        c2=lcost(lay)
        if c2<=c or rng.random()<math.exp((c-c2)/T): c=c2
        else: lay[i],lay[j]=lay[j],lay[i]
        T*=0.9997
    return c, lay
run = make_beam(E, ring, n)
best=None
for s in range(int(sys.argv[2])):
    c,lay=sa(s, ring)
    for lam in (0.7,1.0,1.4):
        r=run(lay,width=int(sys.argv[3]),lam=lam)
        if not r: continue
        tq=forward(r[1],lay)
        p=esp(tq,lay)
        print(s,lam,len(r[1]),tq.count_ops().get('sx'),round(p,4),flush=True)
        if best is None or p>best[0]: best=(p,lay,r[1])
print(best)
pickle.dump(best,open('best12_%s.pkl'%sys.argv[1].split(',')[0],'wb'))
