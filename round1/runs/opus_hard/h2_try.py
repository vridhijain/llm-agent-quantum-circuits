from h2_search import *
import itertools,time,random
n=8
path_edges=[(i,i+1) for i in range(7)]
def cube_auts():
    auts=[]
    E=set(frozenset(e) for e in CUBE)
    for p in itertools.permutations(range(8)):
        if all(frozenset((p[a],p[b])) in E for a,b in CUBE): auts.append(p)
    return auts
auts=cube_auts(); print(len(auts))
# canonical labelings mod cube automorphisms
reps=set()
for lab in itertools.permutations(range(8)):
    can=min(tuple(a[x] for x in lab) for a in auts)
    reps.add(can)
reps=sorted(reps); print(len(reps))
import sys
edges=eval(sys.argv[1]) if len(sys.argv)>1 else path_edges
for d in range(11,20):
    t0=time.time(); found=None
    for lab in reps:
        r=solve(8,edges,lab,d)
        if r: found=(lab,r); break
    print(d,found,time.time()-t0,flush=True)
    if found: break
