import h2search as m, h2build as hb, sys, json, random, math, networkx as nx
from common import *
c=int(sys.argv[1]); R=int(sys.argv[2]); W=int(sys.argv[3]); seed=int(sys.argv[4])
rnd=random.Random(seed)
nodes=sorted(n for n,d in nx.single_source_shortest_path_length(m.G,c).items() if d<=R)
H=m.G.subgraph(nodes); dist=dict(nx.all_pairs_shortest_path_length(H))
def sc(pl): return sum(max(0,dist[pl[a]][pl[b]]-1)**1.5 + 0.0 for a,b in m.E)+sum(m.RO[n] for n in pl)*2
pl=rnd.sample(nodes,8); cur=sc(pl)
for it in range(6000):
    p2=list(pl); i=rnd.randrange(8)
    if rnd.random()<0.5:
        n=rnd.choice(nodes)
        if n in p2: continue
        p2[i]=n
    else:
        j=rnd.randrange(8); p2[i],p2[j]=p2[j],p2[i]
    s2=sc(p2)
    if s2<=cur or rnd.random()<math.exp((cur-s2)/0.3): pl,cur=p2,s2
b=m.search(nodes,width=W,init_pl=pl)
if not b: print(sys.argv,None); sys.exit()
qc,outs=hb.circuit_from_ops(b[2],b[1],pl); full=hb.finish(qc,outs)
e=esp(full,outs)
print(sys.argv[1:],len(nodes),round(e,4),dict(full.count_ops()),flush=True)
json.dump({'ops':b[2],'esp':e,'outs':outs,'init':pl},open(f'h2b_{c}_{R}_{W}_{seed}.json','w'))
