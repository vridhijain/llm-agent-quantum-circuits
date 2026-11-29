import pp, sys, math, time, networkx as nx
c=int(sys.argv[1]); R=int(sys.argv[2]); W=int(sys.argv[3])
pp.HB=float(sys.argv[5]); pp.NOISE=float(sys.argv[6])
nodes=[n for n,d in nx.single_source_shortest_path_length(pp.G,c).items() if d<=R]
t=time.time()
b,nd=pp.search(nodes,width=W,maxdepth=int(sys.argv[4]),seed=int(sys.argv[7]))
print(sys.argv[5:],time.time()-t, (b[0],math.exp(-b[0]),len(b[2])) if b else None,flush=True)
