import sys, math, random
sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import networkx as nx
from networkx.algorithms import isomorphism
from h2_build_lib import *
from common import *
cz,sx,ro=weights()
Gt=nx.Graph(); Gt.add_edges_from(cz.keys())
def sxcount(lab,mv,ch):
    qc,_,_=logical_circuit(lab,mv,ch)
    c=native(qc,list(range(8))).count_ops(); return c.get('sx',0)+c.get('x',0)
def opt_choice(lab,mv):
    _,_,visits=logical_circuit(lab,mv)
    ch={e:0 for e in visits}; best=sxcount(lab,mv,ch)
    improved=True
    while improved:
        improved=False
        for e,v in visits.items():
            for k in range(len(v)):
                if k==ch[e]: continue
                c2=dict(ch); c2[e]=k; s=sxcount(lab,mv,c2)
                if s<best: best,ch,improved=s,c2,True
    return best,ch
def embed(shape_edges,lab,mv,ch,top=3):
    S=nx.Graph(); S.add_edges_from(shape_edges)
    qc,outs,_=logical_circuit(lab,mv,ch)
    res=[]
    for m in isomorphism.GraphMatcher(Gt,S).subgraph_monomorphisms_iter():
        phys=[None]*8
        for p,w in m.items(): phys[w]=p
        big=native(qc,phys); res.append((esp(big,[phys[o] for o in outs]),phys))
    res.sort(reverse=True); return res[:top]
if __name__=='__main__':
    shape=[tuple(map(int,x.split('-'))) for x in sys.argv[1].split(',')]
    for line in open(sys.argv[2]):
        if not line.startswith('D'): continue
        lab,mv=parse(line)
        s,ch=opt_choice(lab,mv)
        r=embed(shape,lab,mv,ch,1)
        print(len(mv),s,ch,r[0],line.strip(),flush=True)
