import sys, time, pickle, math, random
from drive import *
from regions import cycles12
n=int(sys.argv[1]); E={12:E12,20:E20}[n]
regions=[]
if n==12:
    for c in cycles12():
        c=sorted(c)
        pend=sorted({v for q in c for v in ADJ[q] if v not in c and RO[v]<0.03})
        regions.append(c+pend)
seeds=int(sys.argv[2]); widths=[int(x) for x in sys.argv[3].split(',')]
best=None
for nodes in regions:
    if len(nodes)>24: continue
    for width in widths:
        run=make_beam(E,nodes,n)
        for alpha in (0.7,1.0,1.5,2.5):
            for s in range(seeds):
                c,lay=sa_layout(s*7+int(alpha*10),nodes,n,E,alpha,iters=15000)
                for lam in (0.9,1.2,1.6):
                    r=run(lay,width=width,lam=lam,maxsteps=120)
                    if not r: continue
                    p,tq=evaluate(r,lay,nodes)
                    if best is None or p>best[0]:
                        best=(p,lay,r,nodes)
                        print(round(p,4),len(r[1]),nodes[:3],width,alpha,s,lam,flush=True)
                        pickle.dump(best,open('big%d.pkl'%n,'wb'))
print('done')
