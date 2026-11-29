import itertools, sys
import networkx as nx
n=6
def ham_cycle(edges):
    # edges: set of (i,j) pairs on wires 0..5; does graph contain a 6-cycle through all
    adj={i:set() for i in range(n)}
    for i,j in edges: adj[i].add(j); adj[j].add(i)
    if any(len(adj[i])<2 for i in range(n)): return None
    def dfs(path):
        if len(path)==n:
            return path if path[0] in adj[path[-1]] else None
        for u in adj[path[-1]]:
            if u not in path:
                r=dfs(path+[u])
                if r: return r
    return dfs([0])
def w2(v):
    return bin(v).count('1')==2
def search(G, maxd):
    moves=[(a,b) for a,b in G.edges()]+[(b,a) for a,b in G.edges()]
    start=(tuple(1<<i for i in range(n)), frozenset())
    seen={start:None}; frontier=[start]
    for d in range(1,maxd+1):
        new=[]
        for st in frontier:
            fr,vis=st
            for c,t in moves:
                f=list(fr); f[t]^=f[c]; f=tuple(f)
                v=vis|({f[t]} if w2(f[t]) else set())
                s=(f,frozenset(v))
                if s in seen: continue
                seen[s]=(st,(c,t)); new.append(s)
                # all rows of initial frame f are also visited (rz at very start)
                allv=set(v)|{r for r in f if w2(r)}
                E=[tuple(i for i in range(n) if (p>>i)&1) for p in allv]
                hc=ham_cycle(E)
                if hc:
                    # reconstruct
                    path=[]; cur=s
                    while seen[cur] is not None:
                        prev,mv=seen[cur]; path.append(mv); cur=prev
                    return d,hc,path,f
        frontier=new
        print(' depth',d,len(frontier),flush=True)
    return None
shapes={
 'path6':[(0,1),(1,2),(2,3),(3,4),(4,5)],
 'T_a':[(0,1),(1,2),(2,3),(3,4),(2,5)],   # degree-3 at 2
 'T_b':[(0,1),(1,2),(2,3),(1,4),(4,5)],   # deg3 at 1, arms 1,2,2
}
for name,E in [(k,v) for k,v in shapes.items() if k in sys.argv[2].split(",")]:
    G=nx.Graph(E); print(name, search(G,int(sys.argv[1])))
