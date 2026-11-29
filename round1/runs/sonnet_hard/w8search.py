import itertools, math, random, numpy as np, networkx as nx
from common import *
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
import w8lib
G=nx.Graph()
for (a,b),p in T['cz'].items():
    if p.error<0.5: G.add_edge(a,b,w=-math.log(1-p.error))
ro={q:-math.log(1-err('measure',[q])) for q in range(133)}
def walks(tree, start):
    """yield step lists [(p,c,kind)] for pool walks covering tree"""
    res=[]
    def rec(v,parent,acc):
        ch=[u for u in tree[v] if u!=parent]
        leaves=[u for u in ch if tree.degree(u)==1]
        non=[u for u in ch if tree.degree(u)>1]
        if len(non)>1: return
        for perm in itertools.permutations(leaves):
            st=acc+[(v,u,'leaf') for u in perm]
            if non:
                rec(non[0],v,st+[(v,non[0],'spine')])
            else:
                res.append(st)
    rec(start,None,[])
    return res
def build_small(steps,nodes):
    # steps in physical ids; map to 0..7
    idx={q:i for i,q in enumerate(nodes)}
    st=[(idx[p],idx[c],k) for p,c,k in steps]
    qc=w8lib.w_circuit(st)
    # phase fix
    sv=Statevector(qc).data
    amps=[sv[1<<i] for i in range(8)]
    ref=amps[0]
    for i in range(8):
        ph=np.angle(amps[i]/ref*abs(ref)/abs(amps[i]))
        qc.rz(-ph,i)
    return qc
def real_esp(qc8,nodes):
    t=transpile(qc8,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=0)
    full=QuantumCircuit(133)
    full.compose(t,qubits=list(nodes),inplace=True)
    return esp(full,nodes),full
def best_for_subset(S):
    H=G.subgraph(S)
    if not nx.is_connected(H): return None
    best=None
    for tree in [nx.minimum_spanning_tree(H,weight='w')]+[None]:
        if tree is None: break
        for start in S:
            for steps in walks(tree,start):
                if len(steps)!=7: continue
                qc8=build_small(steps,list(S))
                e,full=real_esp(qc8,list(S))
                if best is None or e>best[0]: best=(e,steps,full)
    return best
if __name__=="__main__":
    def proxy(S):
        H=G.subgraph(S)
        if len(S)!=8 or not nx.is_connected(H): return 1e9
        t=nx.minimum_spanning_tree(H,weight='w')
        return 2*sum(d['w'] for *_,d in t.edges(data=True))+sum(ro[q] for q in S)
    random.seed(3); pool={}
    for rs in range(150):
        S=set([random.choice(list(G.nodes))])
        while len(S)<8:
            nb={n for s in S for n in G[s]}-S; S.add(random.choice(list(nb)))
        c=proxy(S)
        for it in range(1500):
            out=random.choice(list(S)); S2=S-{out}
            nb={n for s in S2 for n in G[s]}-S2
            S2.add(random.choice(list(nb))); c2=proxy(S2)
            if c2<=c: S,c=S2,c2
            pool[tuple(sorted(S))]=c
    cand=sorted(pool.items(),key=lambda x:x[1])[:40]
    res=[]
    for S,c in cand:
        b=best_for_subset(list(S))
        if b: res.append((b[0],S,b[1])); 
    res.sort(key=lambda x:-x[0])
    for r in res[:5]: print(r)
