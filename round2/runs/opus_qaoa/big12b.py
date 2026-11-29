import sys, time, pickle, math, random
from drive import sa_layout, evaluate
from common import E12
from search import ADJ, RO
from regions import cycles12
import search4
n=12; E=E12
regions=[]
for c in cycles12():
    c=sorted(c)
    pend=sorted({v for q in c for v in ADJ[q] if v not in c and RO[v]<0.03})
    regions.append(c+pend)
regions.sort(key=lambda r: sum(sorted(RO[q] for q in r)[:12]))
best=None
for nodes in regions[:6]:
    run=search4.make_beam(E,nodes,n,sxw=2.0)
    for s in range(int(sys.argv[1])):
        for alpha in (2.0,4.0,6.0):
            c,lay=sa_layout(s*17+int(alpha*10)+500,nodes,n,E,alpha,iters=15000)
            for lam in (1.0,1.5,2.5):
                r=run(lay,width=int(sys.argv[2]),lam=lam,maxsteps=150)
                if not r: continue
                p,tq=evaluate(r,lay,nodes)
                if best is None or p>best[0]:
                    best=(p,lay,r,nodes); pickle.dump(best,open('big12b.pkl','wb'))
                    print(round(p,4),tq.count_ops().get('cz'),nodes[:3],alpha,s,lam,flush=True)
print('done')
