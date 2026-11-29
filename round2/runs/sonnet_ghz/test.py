import sys, math
from ghz_common import *
from qiskit.quantum_info import Clifford, Pauli
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit import transpile
tg = FakeTorino().target
def esp(qc, outs):
    e=1.0
    for inst in qc.data:
        nm=inst.operation.name
        qs=tuple(qc.find_bit(q).index for q in inst.qubits)
        if nm in('rz','id','barrier'): continue
        p=tg[nm][qs].error or 0.0; e*=1-p
    for q in outs: e*=1-(tg['measure'][(q,)].error or 0)
    return e
n=int(sys.argv[1])
r=build_n(n); qc=r["circuit"]; outs=r["output_qubits"]
cl=Clifford(qc)
st=cl.to_operator() if False else None
from qiskit.quantum_info import StabilizerState
s=StabilizerState(qc)
N=133
def P(d):
    l=['I']*N
    for q,c in d.items(): l[q]=c
    return Pauli(''.join(reversed(l)))
ok=s.expectation_value(P({q:'X' for q in outs}))==1
for a,b in zip(outs,outs[1:]): ok&= s.expectation_value(P({a:'Z',b:'Z'}))==1
print("correct",ok, "ESP",esp(qc,outs))
for q in range(133):
    if q not in outs: assert s.expectation_value(P({q:'Z'}))==1
cp=FakeTorino().coupling_map
assert all(tuple(qc.find_bit(x).index for x in i.qubits) in set(map(tuple,cp.get_edges())) for i in qc.data if i.operation.name=='cz')
# baseline
best=0
from qiskit import QuantumCircuit
g=QuantumCircuit(n); g.h(0)
for i in range(n-1): g.cx(i,i+1)
for sd in range(20):
    t=transpile(g,FakeTorino(),optimization_level=3,seed_transpiler=sd)
    lay=t.layout.final_index_layout() if t.layout else None
    outq=[t.layout.final_index_layout()[i] for i in range(n)]
    best=max(best,esp(t,outq))
print("O3 best",best)
