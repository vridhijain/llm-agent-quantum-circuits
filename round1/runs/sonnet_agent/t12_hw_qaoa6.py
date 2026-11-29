from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
PATH=[11,12,18,31,32,33]
def build():
    b=FakeTorino(); q=QuantumCircuit(6); q.h(range(6))
    for i,j in [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]: q.rzz(2*0.6,i,j)
    for i in range(6): q.rx(2*0.3,i)
    qc=transpile(q,b,initial_layout=PATH,optimization_level=3,seed_transpiler=1)
    out=list(qc.layout.final_index_layout(filter_ancillas=True))
    return {"circuit":qc,"output_qubits":out}
