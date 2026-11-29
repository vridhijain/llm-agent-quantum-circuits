import math, random
from common import *
cz,sx,ro=weights()
L=lambda e:-math.log(max(1-e,1e-9))
adj={}
for (a,b),e in cz.items():
    adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
nw={q:2*L(sx[q])+L(ro[q]) for q in sx}
ew={k:L(v) for k,v in cz.items()}
def E(a,b): return ew[(min(a,b),max(a,b))]
K=16
def mst_cost(S):
    # min spanning tree cost over induced subgraph (tree since girth 12 mostly) + node weights - best root sx
    S=set(S); start=next(iter(S)); seen={start}; c=0
    import heapq
    h=[(E(start,n),n) for n in adj[start] if n in S]; heapq.heapify(h)
    while h:
        w,n=heapq.heappop(h)
        if n in seen: continue
        seen.add(n); c+=w
        for m in adj[n]:
            if m in S and m not in seen: heapq.heappush(h,(E(n,m),m))
    if len(seen)<len(S): return 1e9
    return c+sum(nw[q] for q in S)-max(L(sx[q]) for q in S)
best=(1e9,None)
random.seed(1)
for root in adj:
    S={root}
    while len(S)<K:
        cand=[(min(E(n,m) for m in adj[n] if m in S)+nw[n],n) for s in S for n in adj[s] if n not in S]
        S.add(min(cand)[1])
    c=mst_cost(S)
    # local search: swap a node
    improved=True
    while improved:
        improved=False
        front={n for s in S for n in adj[s] if n not in S}
        for r in list(S):
            for a in front:
                T=(S-{r})|{a}
                ct=mst_cost(T)
                if ct<c-1e-12: S,c,improved=T,ct,True; break
            if improved: break
    if c<best[0]: best=(c,sorted(S)); print(c,math.exp(-c),best[1])
# simulated annealing from best
gbest=best
for run in range(30):
    S=set(gbest[1]); c=gbest[0]
    Tt=0.05
    for it in range(4000):
        front=list({n for s in S for n in adj[s] if n not in S})
        r=random.choice(list(S)); a=random.choice(front)
        T=(S-{r})|{a}; ct=mst_cost(T)
        if ct<c or random.random()<math.exp(-(ct-c)/Tt):
            S,c=T,ct
            if c<gbest[0]-1e-12: gbest=(c,sorted(S)); print('SA',c,math.exp(-c),gbest[1])
        Tt*=0.999
print(gbest)
