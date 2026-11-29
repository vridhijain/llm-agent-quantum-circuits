from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

# Physical chain of 8 FakeTorino qubits with the lowest CZ errors found in a
# layout search (induced subgraph is a simple path, 7 couplers).
PATH = [37, 33, 32, 31, 18, 12, 11, 10]
ISA = ["cz", "rz", "sx", "x"]


def build():
    backend = FakeTorino()
    logical = QuantumCircuit(8)
    logical.h(0)
    for i in range(7):
        logical.cx(i, i + 1)
    qc = transpile(
        logical,
        basis_gates=ISA,
        coupling_map=backend.coupling_map,
        initial_layout=PATH,
        optimization_level=3,
        seed_transpiler=7,
    )
    final = qc.layout.final_index_layout()
    return {"circuit": qc, "output_qubits": [int(p) for p in final]}
