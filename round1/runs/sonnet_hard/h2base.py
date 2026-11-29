import random, math
from common import *
from qiskit import QuantumCircuit, transpile
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
def logical():
    q=QuantumCircuit(8); q.h(range(8))
    for a,b in E: q.rzz(1.0,a,b)
    for i in range(8): q.rx(0.5,i)
    return q
if __name__=="__main__":
    import networkx as nx
    cm=[list(e) for e in T['cz'].keys()]
    best=0
    for s in range(30):
        t=transpile(logical(),target=T,optimization_level=3,seed_transpiler=s)
        outs=[t.layout.final_index_layout()[i] for i in range(8)] if t.layout else None
        e=esp(t,outs)
        if e>best: best=e; print(s,e,t.count_ops())
