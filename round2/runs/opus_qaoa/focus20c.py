import sys, time, pickle, math, random
from drive import sa_layout, evaluate
from common import E20, E12
import search4
n=int(sys.argv[9]) if len(sys.argv)>9 else 20
E={20:E20,12:E12}[n]
nodes=[int(x) for x in sys.argv[1].split(',')]
seeds=range(int(sys.argv[2]),int(sys.argv[3])); width=int(sys.argv[4]); sxw=float(sys.argv[5]); tag=sys.argv[6]
alphas=[float(x) for x in sys.argv[7].split(',')]; lams=[float(x) for x in sys.argv[8].split(',')]
best=None
DW=float(sys.argv[10]) if len(sys.argv)>10 else 2.0
run=search4.make_beam(E,nodes,n,sxw=sxw,dw=lambda d: DW*d-(DW-1))
for s in seeds:
    for alpha in alphas:
        c,lay=sa_layout(s*13+int(alpha*10)+1000,nodes,n,E,alpha,iters=30000)
        for lam in lams:
            t0=time.time()
            r=run(lay,width=width,lam=lam,maxsteps=200)
            if not r: print('fail',s,alpha,lam,round(time.time()-t0),flush=True); continue
            p,tq=evaluate(r,lay,nodes)
            print(round(p,4),len(r[1]),tq.count_ops().get('cz'),tq.count_ops().get('sx'),width,alpha,s,lam,round(time.time()-t0),flush=True)
            if best is None or p>best[0]:
                best=(p,lay,r,nodes)
                pickle.dump(best,open('f20_%s.pkl'%tag,'wb'))
print('done')
