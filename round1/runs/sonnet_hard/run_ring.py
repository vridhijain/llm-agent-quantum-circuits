import h2search as m, networkx as nx, sys, math
ring=[29, 30, 31, 32, 33, 36, 37, 48, 49, 50, 51, 52]
nodes=set(ring)|{n for r in ring for n in m.G[r]}
print(len(nodes))
if len(sys.argv)>2:
    for u,v,d in m.G.edges(data=True): pass
b=m.search(sorted(nodes),width=int(sys.argv[1]))
print(math.exp(-b[0]),b[1])
cz=0
for o in b[2]:
    print(o)
