import math, itertools, numpy as np, networkx as nx
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
b=FakeTorino(); t=b.target
G=nx.Graph()
for (u,v),p in t['cz'].items():
    if p.error<0.5: G.add_edge(u,v)
g,be=0.6,0.3
def logical():
    qc=QuantumCircuit(6); qc.h(range(6))
    qc.rz(2*g,1); qc.rz(2*g,5)
    for k in [4,3,2,1]:
        qc.cx(k,k+1); qc.rz(2*g,k+1)
    for k in [0,1,2,3,4]:
        qc.cx(k,k+1)
    qc.rx(2*be,range(6)); return qc
L=logical()
def score(qc):
    s=1.0
    for inst in qc.data:
        qs=tuple(qc.find_bit(x).index for x in inst.qubits); e=t[inst.operation.name][qs].error or 0
        s*=1-e
    return s
# enumerate simple paths of 6 nodes
paths=set()
def dfs(p):
    if len(p)==6: paths.add(tuple(p)); return
    for u in G[p[-1]]:
        if u not in p: dfs(p+[u])
for v in G: dfs([v])
print(len(paths))
# quick estimate
def est(p):
    c=1.0
    c*=1-t['cz'][(p[0],p[1])].error
    for i in range(1,5): c*=(1-t['cz'][(p[i],p[i+1])].error)**2
    for q in p: c*=(1-t['sx'][(q,)].error)**3
    return c
cand=sorted(paths,key=est,reverse=True)[:40]
res=[]
for p in cand:
    best=None
    for seed in range(3):
        tq=transpile(L,b,initial_layout=list(p),optimization_level=3,seed_transpiler=seed)
        s=score(tq); fl=tq.layout.final_index_layout() if tq.layout else None
        if best is None or s>best[0]: best=(s,seed,tq.count_ops(),fl)
    res.append((best[0],p,best[1:],est(p)))
res.sort(reverse=True)
for r in res[:8]: print(r)
