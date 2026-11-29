from common import *
import h3_hw_w8 as m
r=m.build(); qc=r['circuit']; o=r['output_qubits']
isa_check(qc)
psi=np.zeros(256,complex)
for k in range(8): psi[1<<k]=1/np.sqrt(8)
print(fidelity(qc,o,psi), esp(qc,o), qc.count_ops())
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
b=FakeTorino()
g=QuantumCircuit(8); g.prepare_state(psi)
best=0
for s in range(3):
    tq=transpile(g,b,optimization_level=3,seed_transpiler=s)
    lay=tq.layout.final_index_layout()
    best=max(best,esp(tq,lay)); print(tq.count_ops())
print('baseline',best)
