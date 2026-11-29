import math, sys, random, time
import networkx as nx
from common import *
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
EV={(1<<a)|(1<<b):k for k,(a,b) in enumerate(E)}
G=nx.Graph()
for (a,b),p in T['cz'].items():
    if p.error<0.5: G.add_edge(a,b,w=-math.log(1-p.error))
RO={q:-math.log(1-err('measure',[q])) for q in range(133)}
HR=1.0;HB=0.5;NOISE=0.0
def search(nodes,width=200,maxdepth=70,ro_w=1.0,seed=0):
    rnd=random.Random(seed)
    nodes=sorted(nodes); ix={n:i for i,n in enumerate(nodes)}
    N=len(nodes)
    dedges=[]
    for u,v,d in G.subgraph(nodes).edges(data=True):
        dedges.append((ix[u],ix[v],d['w'])); dedges.append((ix[v],ix[u],d['w']))
    wmin=min(w for *_,w in dedges)
    full=(1<<12)-1
    # state: (wires tuple, harvmask, nintro)
    init=(tuple([0]*N),0,0)
    # per-state record: g, ops
    beam={init:(0.0,())}
    best=None
    def h(st):
        wires,hm,ni=st
        rem=12-bin(hm).count('1')
        bad=sum(1 for x in wires if x and (x&(x-1))!=0)  # non-unit nonzero
        return (rem*HR+ bad*HB)*wmin
    for depth in range(maxdepth):
        new={}
        for st,(g,ops) in beam.items():
            wires,hm,ni=st
            if hm==full and all((x==0 or (x&(x-1))==0) for x in wires) and ni==8:
                fin=g+sum(RO[nodes[i]] for i,x in enumerate(wires) if x)*ro_w
                if best is None or fin<best[0]: best=(fin,wires,ops)
                continue
            for (c,t,w) in dedges:
                wc,wt=wires[c],wires[t]
                cand=[]
                if wc and wt:
                    cand.append((wires,ni,(c,t,None)))
                elif wc and not wt:
                    cand.append((wires,ni,(c,t,None)))      # copy
                    if ni<8:
                        cand.append((wires,ni,(c,t,'introT')))
                elif (not wc) and (not wt):
                    if ni<8: cand.append((wires,ni,(c,t,'introCcopy')))
                elif (not wc) and wt:
                    if ni<8: cand.append((wires,ni,(c,t,'introC')))
                for _,ni0,(c_,t_,mode) in cand:
                    wl=list(wires)
                    if mode=='introT':
                        wl[t]=1<<ni; nn=ni+1
                    elif mode=='introCcopy':
                        wl[c]=1<<ni; nn=ni+1
                    elif mode=='introC':
                        wl[c]=1<<ni; nn=ni+1
                    else: nn=ni
                    wl[t]=wl[t]^wl[c]
                    if wl[t]==0 and mode is None and wires[c]==wires[t]: pass
                    hm2=hm
                    for x in (wl[t],):
                        k=EV.get(x)
                        if k is not None: hm2|=1<<k
                    # harvest also for intro modes on c wire? c unchanged unit
                    key=(tuple(wl),hm2,nn)
                    g2=g+w
                    if key not in new or new[key][0]>g2:
                        new[key]=(g2,ops+((c,t,mode,nn-1 if mode else None),))
        if not new and best: break
        by={}
        for kv in new.items(): by.setdefault(bin(kv[0][1]).count('1'),[]).append(kv)
        items=[]
        for pc,l in by.items():
            l.sort(key=lambda kv:kv[1][0]+h(kv[0])+rnd.random()*NOISE*wmin); items+=l[:width if pc<12 else width*3]
        beam=dict(items)
        # randomization none
    return best,nodes
if __name__=="__main__":
    ring=[29, 30, 31, 32, 33, 36, 37, 48, 49, 50, 51, 52]
    nodes=set(ring)|{n for r in ring for n in G[r]}
    t=time.time()
    b,nd=search(nodes,width=int(sys.argv[1]))
    print(time.time()-t)
    print(b[0],math.exp(-b[0]),len(b[2]))
    print(b[2])
