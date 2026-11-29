import sys, time, pickle, math, random
from drive import *
n=12; E=E12
nodes=[int(x) for x in sys.argv[1].split(',')]
seeds=range(int(sys.argv[2]),int(sys.argv[3])); width=int(sys.argv[4]); sxw=float(sys.argv[5]); tag=sys.argv[6]
best=None
ALPHAS=[float(x) for x in sys.argv[7].split(",")] if len(sys.argv)>7 else (1.0,1.5,2.5,4.0)
run=make_beam(E,nodes,n,sxw=sxw)
for s in seeds:
    for alpha in ALPHAS:
        c,lay=sa_layout(s*13+int(alpha*10),nodes,n,E,alpha,iters=15000)
        for lam in (0.9,1.2,1.6):
            r=run(lay,width=width,lam=lam,maxsteps=120)
            if not r: continue
            p,tq=evaluate(r,lay,nodes)
            if best is None or p>best[0]:
                best=(p,lay,r,nodes)
                print(round(p,4),len(r[1]),tq.count_ops().get('cz'),tq.count_ops().get('sx'),width,alpha,s,lam,flush=True)
                pickle.dump(best,open('f12_%s.pkl'%tag,'wb'))
print('done')
