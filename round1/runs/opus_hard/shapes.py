import networkx as nx
from common import weights
cz,sx,ro=weights()
G=nx.Graph(); G.add_edges_from(cz.keys())
# enumerate connected 8-subsets
subsets=set()
def grow(S,front,banned):
    # standard ESU-like enumeration
    pass
from itertools import combinations
res=set()
def rec(S, ext, v):
    if len(S)==8: res.add(frozenset(S)); return
    ext=set(ext)
    while ext:
        w=ext.pop()
        newext=ext|{u for u in G[w] if u>v and u not in S and all(u not in G[s] for s in S)}
        rec(S|{w}, newext, v)
for v in G.nodes:
    rec({v},{u for u in G[v] if u>v},v)
print(len(res))
classes={}
for S in res:
    H=G.subgraph(S)
    key=nx.weisfeiler_lehman_graph_hash(H)
    lst=classes.setdefault(key,[])
    if not any(nx.is_isomorphic(H,G.subgraph(x[0])) for x in lst[:1]): pass
    lst.append(sorted(S))
for k,v in classes.items():
    H=nx.convert_node_labels_to_integers(G.subgraph(v[0]))
    print(k[:6],len(v),sorted(d for _,d in H.degree()),list(H.edges()))
import pickle; pickle.dump(classes,open('shapes.pkl','wb'))
