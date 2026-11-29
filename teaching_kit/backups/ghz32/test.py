import time, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino
from ghz32_chip import build
be=FakeTorino(); t=be.target
def esp(qc, outs):
    p=1.0
    for ins in qc.data:
        nm=ins.operation.name
        if nm in('rz','barrier'): 
            pass
        qs=tuple(qc.find_bit(q).index for q in ins.qubits)
        pr=t[nm].get(qs)
        if pr is None: raise Exception((nm,qs))
        p*=1-(pr.error or 0)
    for q in outs: p*=1-t['measure'][(q,)].error
    return p
t0=time.time(); r=build(); print('time',time.time()-t0)
qc=r['circuit']; o=r['output_qubits']
print(qc.count_ops(), qc.num_qubits, len(set(o)))
# correctness: stabilizer sim of Clifford circuit
from qiskit.quantum_info import Clifford, Statevector
import math
# rz(pi/2) is clifford; use stabilizer via Clifford
cl=Clifford(qc)
# check state: Z_i Z_j stabilizers and X^all on outputs
from qiskit.quantum_info import Pauli
st=cl.to_circuit()
from qiskit.quantum_info import StabilizerState
ss=StabilizerState(cl)
n=133
def P(d):
    s=['I']*n
    for q,c in d.items(): s[n-1-q]=c
    return Pauli(''.join(s))
ok=all(ss.expectation_value(P({o[0]:'Z',o[i]:'Z'}))==1 for i in range(1,32))
ok&=ss.expectation_value(P({q:'X' for q in o}))==1
others=[q for q in range(n) if q not in o]
ok&=all(ss.expectation_value(P({q:'Z'}))==1 for q in others)
print('correct',ok)
print('mine',esp(qc,o))
g=QuantumCircuit(32); g.h(0)
for i in range(31): g.cx(i,i+1)
b=max((esp(x,[x.layout.final_index_layout()[i] for i in range(32)]) for x in [transpile(g,be,optimization_level=3,seed_transpiler=s) for s in range(5)]))
print('O3 best of 5',b)
