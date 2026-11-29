import math, heapq, sys, random, itertools
import networkx as nx
from common import *
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
G=nx.Graph()
for (a,b),p in T['cz'].items():
    if p.error<0.5: G.add_edge(a,b,w=-math.log(1-p.error))
RO={q:-math.log(1-err('measure',[q])) for q in range(133)}

HD=1.0
def search(nodes, width=1500, wscale=1.0, init_pl=None):
    H=G.subgraph(nodes)
    dist=dict(nx.all_pairs_shortest_path_length(H))
    wmin=min(d['w'] for *_,d in H.edges(data=True))
    edges=[(u,v,d['w']) for u,v,d in H.edges(data=True)]
    adj={u:list(H[u]) for u in H}
    # state: (placement tuple len8 of node or -1, doneMask) ; ops list kept separately
    init=(tuple(init_pl) if init_pl else (-1,)*8,0)
    beam={init:(0.0,[])}
    full=(1<<12)-1
    best=None
    for depth in range(120):
        new={}
        for (pl,mask),(g,ops) in beam.items():
            if mask==full:
                fin=g+sum(RO[x] for x in pl)
                if best is None or fin<best[0]: best=(fin,pl,ops)
                continue
            occ={n:i for i,n in enumerate(pl) if n>=0}
            def push(pl2,mask2,g2,op):
                k=(tuple(pl2),mask2)
                if k not in new or new[k][0]>g2: new[k]=(g2,ops+[op])
            for (u0,v0,w) in edges:
                for (u,v) in ((u0,v0),(v0,u0)):
                    a=occ.get(u); b=occ.get(v)
                    # ZZ edges
                    if a is not None and b is not None:
                        ei=None
                        for k,(x,y) in enumerate(E):
                            if {x,y}=={a,b}: ei=k
                        if u<v:
                            if ei is not None and not mask>>ei&1:
                                push(pl,mask|1<<ei,g+2*w,('zz',u,v))
                                pl2=list(pl); pl2[a]=v; pl2[b]=u
                                push(pl2,mask|1<<ei,g+3*w,('zzswap',u,v))
                            # swap only
                            pl2=list(pl); pl2[a]=v; pl2[b]=u
                            push(pl2,mask,g+3*w,('swap',u,v))
                    elif a is not None and b is None:
                        pl2=list(pl); pl2[a]=v
                        push(pl2,mask,g+2*w,('move',u,v))   # move into empty: swap (cost 3; could be 2 w/ fresh |0>)
                        # ZZ with unplaced neighbor logical c at empty v
                        for c in range(8):
                            if pl[c]<0:
                                ei=None
                                for k,(x,y) in enumerate(E):
                                    if {x,y}=={a,c} and not mask>>k&1: ei=k
                                if ei is not None:
                                    pl2=list(pl); pl2[c]=v
                                    push(pl2,mask|1<<ei,g+2*w,('zz',u,v,'new',c))
                    elif a is None and b is None and u<v:
                        for k,(x,y) in enumerate(E):
                            if not mask>>k&1 and pl[x]<0 and pl[y]<0:
                                pl2=list(pl); pl2[x]=u; pl2[y]=v
                                push(pl2,mask|1<<k,g+2*w,('zz',u,v,'new2',x,y))
                    # a None, b placed: handled by symmetric (u,v) swap order
        if not new: break
        def h(k):
            pl,mask=k; s=0
            for i,(x,y) in enumerate(E):
                if not mask>>i&1:
                    s+=2*wmin
                    if pl[x]>=0 and pl[y]>=0: s+=max(0,dist[pl[x]][pl[y]]-1)*HD*wmin
            return s
        by={}
        for kv in new.items(): by.setdefault(bin(kv[0][1]).count('1'),[]).append(kv)
        items=[]
        for pc,l in by.items():
            l.sort(key=lambda kv:kv[1][0]+h(kv[0])); items+=l[:width]
        beam=dict(items)
    return best
if __name__=="__main__":
    c=int(sys.argv[1]); R=int(sys.argv[2])
    nodes=[n for n,d in nx.single_source_shortest_path_length(G,c).items() if d<=R]
    print(len(nodes))
    b=search(nodes,width=int(sys.argv[3]))
    print(math.exp(-b[0]),b[1]); 
    for o in b[2]: print(o)
