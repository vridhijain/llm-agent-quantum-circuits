import h2search as m, h2build as hb, sys, json, networkx as nx
from common import *
c=int(sys.argv[1]); R=int(sys.argv[2]); W=int(sys.argv[3]); m.HD=float(sys.argv[4])
nodes=sorted(n for n,d in nx.single_source_shortest_path_length(m.G,c).items() if d<=R)
b=m.search(nodes,width=W)
if not b: print(sys.argv,None); sys.exit()
qc,outs=hb.circuit_from_ops(b[2],b[1]); full=hb.finish(qc,outs)
e=esp(full,outs)
print(sys.argv[1:],len(nodes),e,dict(full.count_ops()),flush=True)
json.dump({'ops':b[2],'esp':e,'outs':outs},open(f'h2res_{c}_{R}_{W}_{sys.argv[4]}.json','w'))
