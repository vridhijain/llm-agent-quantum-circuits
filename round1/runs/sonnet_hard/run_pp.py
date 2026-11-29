import pp, sys, math, time, networkx as nx
c=int(sys.argv[1]); R=int(sys.argv[2]); W=int(sys.argv[3])
nodes=[n for n,d in nx.single_source_shortest_path_length(pp.G,c).items() if d<=R]
print(len(nodes))
t=time.time()
b,nd=pp.search(nodes,width=W,maxdepth=int(sys.argv[4]))
print(time.time()-t)
if b: print(b[0],math.exp(-b[0]),len(b[2])); print([nd[i] for i in range(len(nd))]); print(b[2])
else: print(None)
