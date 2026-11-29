import math, networkx as nx
from qiskit_ibm_runtime.fake_provider import FakeTorino
b=FakeTorino(); t=b.target
G=nx.Graph()
for (u,v),p in t['cz'].items():
    if p.error is not None and p.error<0.5: G.add_edge(u,v,w=-math.log(1-p.error),e=p.error)
sx={q[0]:t['sx'][q].error for q in t['sx']}
sxw={q:-math.log(1-e) for q,e in sx.items()}
K=8
# ESU enumeration
best=[]
def extend(sub, ext, v):
    if len(sub)==K:
        yield frozenset(sub); return
    ext=set(ext)
    while ext:
        w=ext.pop()
        nb={u for u in G[w] if u>v and u not in sub and all(u not in G[s] for s in sub)} 
        yield from extend(sub|{w}, ext|nb, v)
cnt=0; res=[]
for v in G.nodes:
    for S in extend({v},{u for u in G[v] if u>v},v):
        cnt+=1
        H=G.subgraph(S); T=nx.minimum_spanning_tree(H,weight='w')
        c=sum(d['w'] for _,_,d in T.edges(data=True)) + 2*sum(sxw[q] for q in S) - max(sxw[q] for q in S)
        res.append((c,S,T))
res.sort(key=lambda x:x[0])
print(cnt)
for c,S,T in res[:5]:
    print(math.exp(-c), sorted(S), sorted(T.edges()))
