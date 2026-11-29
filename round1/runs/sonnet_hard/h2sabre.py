import sys, math, networkx as nx
from common import *
from h2base import logical
from qiskit import transpile, QuantumCircuit
from qiskit.transpiler import CouplingMap
G=nx.Graph()
for (a,b),p in T['cz'].items():
    if p.error<0.5: G.add_edge(a,b)
def run(nodes,seeds,lt=20,st=20):
    nodes=sorted(nodes); ix={n:i for i,n in enumerate(nodes)}
    cm=CouplingMap([[ix[u],ix[v]] for u,v in G.subgraph(nodes).edges()]+[[ix[v],ix[u]] for u,v in G.subgraph(nodes).edges()])
    best=None
    for s in seeds:
        t=transpile(logical(),coupling_map=cm,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=s,layout_method='sabre',routing_method='sabre')
        fl=t.layout.final_index_layout()
        outs=[nodes[fl[i]] for i in range(8)]
        full=QuantumCircuit(133); full.compose(t,qubits=nodes[:t.num_qubits] if False else nodes,inplace=True)
        e=esp(full,outs)
        if best is None or e>best[0]: best=(e,s,dict(t.count_ops()),outs,full)
    return best
if __name__=="__main__":
    c=int(sys.argv[1]); R=int(sys.argv[2])
    nodes=[n for n,d in nx.single_source_shortest_path_length(G,c).items() if d<=R]
    b=run(nodes,range(int(sys.argv[3])))
    print(c,R,len(nodes),b[:4])
