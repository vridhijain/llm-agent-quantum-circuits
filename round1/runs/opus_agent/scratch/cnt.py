import networkx as nx
from qiskit_ibm_runtime.fake_provider import FakeTorino
t=FakeTorino().target
G=nx.Graph()
for (u,v),p in t['cz'].items():
    if p.error<0.5: G.add_edge(u,v)
print(G.number_of_nodes(), G.number_of_edges(), [ (u,v) for (u,v),p in t['cz'].items() if p.error>=0.5])
L={frozenset([v]) for v in G}
for k in range(2,9):
    L={S|{u} for S in L for s in S for u in G[s] if u not in S}
    print(k,len(L))
