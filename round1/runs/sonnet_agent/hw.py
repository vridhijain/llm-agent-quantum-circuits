import numpy as np, itertools, sys
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
b=FakeTorino(); t=b.target
def esp(qc):
    p=1.0
    for ins in qc.data:
        n=ins.operation.name
        if n in('rz','barrier'): continue
        qs=tuple(qc.find_bit(q).index for q in ins.qubits)
        try: e=t[n][qs].error or 0
        except Exception: e=0
        p*=1-e
    return p
cm=b.coupling_map; edges=set(map(tuple,cm.get_edges()))
adj={}
for a,c in edges: adj.setdefault(a,set()).add(c)
def ghz_circ(n,path):
    qc=QuantumCircuit(133)
    return qc
def paths(n,limit=4000):
    import random; random.seed(1); res=set()
    for _ in range(limit*5):
        s=random.choice(list(adj)); p=[s]
        while len(p)<n:
            nx=[x for x in adj[p[-1]] if x not in p and (x,p[-1]) in edges]
            if not nx: break
            p.append(random.choice(nx))
        if len(p)==n: res.add(tuple(p))
    return res
def run(logical,n,cands):
    best=(0,None)
    for pth in cands:
        qc=transpile(logical,b,initial_layout=list(pth),optimization_level=3,seed_transpiler=1)
        e=esp(qc)
        if e>best[0]: best=(e,pth,qc)
    return best
if __name__=="__main__":
    g=QuantumCircuit(8); g.h(0)
    for i in range(7): g.cx(i,i+1)
    # also try star-ish: BFS-tree GHZ is handled by transpile only for paths; use paths
    r=run(g,8,paths(8)); print('ghz',r[0],r[1])
    E=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]
    q=QuantumCircuit(6); q.h(range(6))
    for i,j in E: q.rzz(1.2,i,j)
    for i in range(6): q.rx(0.6,i)
    # ring of 6: heavy-hex has hexagon cycles of 12; 6-cycles don't exist -> routing; use paths and let transpile route
    r2=run(q,6,list(paths(6,1500))[:400]); print('qaoa',r2[0],r2[1])
