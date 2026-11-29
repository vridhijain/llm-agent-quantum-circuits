from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

GAMMA = 0.6
BETA = 0.3
RING = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
# Initial physical placement (ring is not a subgraph of FakeTorino, so the
# transpiler routes with SWAPs; this placement gave the best estimated
# success probability in a layout/seed search).
LAYOUT = [11, 12, 18, 31, 32, 33]
ISA = ["cz", "rz", "sx", "x"]


def build():
    backend = FakeTorino()
    logical = QuantumCircuit(6)
    logical.h(range(6))
    for i, j in RING:
        logical.rzz(2 * GAMMA, i, j)  # exp(-i gamma Z_i Z_j)
    for i in range(6):
        logical.rx(2 * BETA, i)  # exp(-i beta X_i)
    qc = transpile(
        logical,
        basis_gates=ISA,
        coupling_map=backend.coupling_map,
        initial_layout=LAYOUT,
        optimization_level=3,
        seed_transpiler=11,
    )
    final = qc.layout.final_index_layout()
    return {"circuit": qc, "output_qubits": [int(p) for p in final]}
