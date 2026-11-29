import sys
from search import *
k=int(sys.argv[1]); S=set(map(int,sys.argv[2].strip('[]').split(',')))
cur,_=mst_cost(S); improved=True
while improved:
    improved=False
    for out in sorted(S):
        for inn in sorted({b for a in S for b in adj[a]}-S):
            S2=(S-{out})|{inn}; c,_=mst_cost(S2)
            if c is not None and c<cur-1e-12: S,cur=S2,c; improved=True; print('improved',math.exp(-c))
print(math.exp(-cur)); print(sorted(S))
