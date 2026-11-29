from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
PATH=[37,33,32,31,18,12,11,10]
def build():
    b=FakeTorino(); g=QuantumCircuit(8); g.h(0)
    for i in range(7): g.cx(i,i+1)
    qc=transpile(g,b,initial_layout=PATH,optimization_level=3,seed_transpiler=1)
    out=list(qc.layout.final_index_layout(filter_ancillas=True))
    return {"circuit":qc,"output_qubits":out}
