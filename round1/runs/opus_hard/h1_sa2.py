exec(open('h1_search.py').read().split('best=(1e9,None)')[0])
import random
gbest=(1e9,None)
for seed in range(40):
    random.seed(seed)
    root=random.choice(list(adj)); S={root}
    while len(S)<K: S.add(random.choice([n for s in S for n in adj[s] if n not in S]))
    c=mst_cost(S); T=0.2
    for it in range(6000):
        front=list({n for s in S for n in adj[s] if n not in S})
        r=random.choice(list(S)); a=random.choice(front)
        N=(S-{r})|{a}; cn=mst_cost(N)
        if cn<c or random.random()<math.exp(-(cn-c)/T): S,c=N,cn
        if c<gbest[0]-1e-12: gbest=(c,sorted(S))
        T*=0.999
print(gbest, math.exp(-gbest[0]))
