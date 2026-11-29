import sys, pickle, networkx as nx
sys.argv=[sys.argv[0],'0','none']
exec(open('scratch/pp_search.py').read().split('shapes={')[0])
def search_all(G, D):
    moves=[(a,b) for a,b in G.edges()]+[(b,a) for a,b in G.edges()]
    start=(tuple(1<<i for i in range(n)), frozenset())
    seen={start:None}; frontier=[start]; sols=[]
    for d in range(1,D+1):
        new=[]
        for st in frontier:
            fr,vis=st
            for c,t in moves:
                f=list(fr); f[t]^=f[c]; f=tuple(f)
                v=vis|({f[t]} if w2(f[t]) else set())
                s=(f,frozenset(v))
                if s in seen: continue
                seen[s]=(st,(c,t)); new.append(s)
                if d==D:
                    allv=set(v)|{r for r in f if w2(r)}
                    E=[tuple(i for i in range(n) if (p>>i)&1) for p in allv]
                    hc=ham_cycle(E)
                    if hc:
                        path=[]; cur=s
                        while seen[cur] is not None:
                            prev,mv=seen[cur]; path.append(mv); cur=prev
                        sols.append((hc,path,f))
        frontier=new
    return sols
shapes={'path6':[(0,1),(1,2),(2,3),(3,4),(4,5)],'T_a':[(0,1),(1,2),(2,3),(3,4),(2,5)],'T_b':[(0,1),(1,2),(2,3),(1,4),(4,5)]}
out={}
for k,E in shapes.items():
    s=search_all(nx.Graph(E),9); print(k,len(s),flush=True); out[k]=s
pickle.dump(out,open('scratch/sols9.pkl','wb'))
