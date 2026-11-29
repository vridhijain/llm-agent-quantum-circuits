from common import *
import random, math, networkx as nx
G=nx.Graph()
for (a,b),p in T['cz'].items():
    if p.error<0.5: G.add_edge(a,b,w=-math.log(1-p.error))
ro={q:-math.log(1-err('measure',[q])) for q in range(133)}
sxc={q:-math.log(1-err('sx',[q])) for q in range(133)}
def cost(S):
    H=G.subgraph(S)
    if len(S)!=16 or not nx.is_connected(H): return 1e9
    t=nx.minimum_spanning_tree(H,weight='w')
    return sum(d['w'] for *_,d in t.edges(data=True))+sum(ro[q]+2*sxc[q] for q in S)
random.seed(7)
best=None
for rs in range(250):
    S=set([random.choice(list(G.nodes))])
    while len(S)<16:
        nb={n for s in S for n in G[s]}-S
        S.add(random.choice(list(nb)))
    c=cost(S)
    for it in range(4000):
        out=random.choice(list(S)); S2=S-{out}
        nb={n for s in S2 for n in G[s]}-S2
        if not nb: continue
        S2.add(random.choice(list(nb)))
        c2=cost(S2)
        if c2<=c: S,c=S2,c2
    if best is None or c<best[0]: best=(c,sorted(S)); print(best,math.exp(-c))
