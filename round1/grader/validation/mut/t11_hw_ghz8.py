import numpy as np
from qiskit import QuantumCircuit, transpile

from qiskit_ibm_runtime.fake_provider import FakeTorino
def build():
    qc=QuantumCircuit(8); qc.h(0); [qc.cx(i,i+1) for i in range(7)]
    if False:
        t=transpile(qc, FakeTorino(), optimization_level=3, seed_transpiler=0)
        return {"circuit": t, "output_qubits": t.layout.final_index_layout()}
    from qiskit import QuantumCircuit as Q
    big=Q(133); big.compose(qc, range(qc.num_qubits), inplace=True)
    return {"circuit": big, "output_qubits": list(range(qc.num_qubits))}
