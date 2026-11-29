import sys, time, pickle, random
from drive import evaluate
from common import E20, E12
import search4
pk=sys.argv[1]; n=int(sys.argv[2]); tag=sys.argv[3]; iters=int(sys.argv[4]); width=int(sys.argv[5])
E={20:E20,12:E12}[n]
best=pickle.load(open(pk,'rb'))
p0,lay,r,nodes=best
import os
DW=float(os.environ.get("DW","2"))
run=search4.make_beam(E,nodes,n,sxw=2.0,dw=lambda d: DW*d-(DW-1))
rng=random.Random(int(sys.argv[6]) if len(sys.argv)>6 else 0)
print('start',p0,len(r[1]),flush=True)
for it in range(iters):
    seq=best[2][1]
    k=rng.randrange(0,max(1,int(len(seq)*0.8)))
    lam=rng.choice([1.5,2.0,2.5,3.0,3.5])
    noise=rng.choice([0.0,0.0,0.5,1.0])
    t0=time.time()
    rr=run(lay,width=width,lam=lam,noise=noise,seed=it,maxsteps=200,prefix=[(c,t) for c,t,_ in seq[:k]])
    if not rr: continue
    full=(rr[0], [x for x in rr[1]], rr[2])
    pp,tq=evaluate(full,lay,nodes)
    print(it,k,lam,noise,len(rr[1]),tq.count_ops().get('cz'),round(pp,4),round(time.time()-t0),flush=True)
    if pp>best[0]:
        best=(pp,lay,full,nodes); pickle.dump(best,open('lns_%s.pkl'%tag,'wb'))
        print('improved',pp,flush=True)
