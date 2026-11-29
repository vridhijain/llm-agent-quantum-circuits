import sys, math, random
sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import networkx as nx
from networkx.algorithms import isomorphism
from h2_build_lib import *
from common import *
cz,sx,ro=weights()
Gt=nx.Graph(); Gt.add_edges_from(cz.keys())
def run(shape_edges,line,nchoice=30,top=5):
    lab,mv=parse(line)
    S=nx.Graph(); S.add_edges_from(shape_edges)
    qc0,outs,visits=logical_circuit(lab,mv)
    # pick rz placement minimizing sx on abstract level using uniform weights first
    best_choice=None; bsx=1e9
    rng=random.Random(0)
    multi=[e for e,v in visits.items() if len(v)>1]
    cands=[{}]+[{e:rng.randrange(len(visits[e])) for e in multi} for _ in range(nchoice)]
    phys0=list(range(8))
    for ch in cands:
        qc,_,_=logical_circuit(lab,mv,ch)
        n=native(qc,[0,1,2,3,4,5,6,7]+[]) if False else None
        big=native(qc,list(range(8)))
        s=big.count_ops().get('sx',0)+big.count_ops().get('x',0)
        if s<bsx: bsx=s; best_choice=ch
    qc,outs,_=logical_circuit(lab,mv,best_choice)
    res=[]
    GM=isomorphism.GraphMatcher(Gt,S)
    for m in GM.subgraph_monomorphisms_iter():
        phys=[None]*8
        for p,w in m.items(): phys[w]=p
        big=native(qc,phys)
        e=esp(big,[phys[o] for o in outs])
        res.append((e,phys))
    res.sort(reverse=True)
    return bsx,best_choice,res[:top],qc,outs
if __name__=='__main__':
    shape=[tuple(map(int,x.split('-'))) for x in sys.argv[1].split(',')]
    line=open(sys.argv[2]).read().strip().splitlines()[0]
    bsx,ch,res,qc,outs=run(shape,line)
    print('sx',bsx,ch); 
    for r in res: print(r)
