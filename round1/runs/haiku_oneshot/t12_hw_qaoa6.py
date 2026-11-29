from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

GAMMA = 0.6
BETA = 0.3
EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]


def build():
    # Logical 6-qubit ring QAOA p=1, then transpile to FakeTorino (level 3).
    backend = FakeTorino()
    logical = QuantumCircuit(6, name="t12_hw_qaoa6")
    for q in range(6):
        logical.h(q)
    for i, j in EDGES:
        logical.rzz(2 * GAMMA, i, j)
    for q in range(6):
        logical.rx(2 * BETA, q)
    tqc = transpile(
        logical,
        backend=backend,
        optimization_level=3,
        seed_transpiler=7,
    )
    final = tqc.layout.final_index_layout()
    output_qubits = [int(p) for p in final[:6]]
    return {"circuit": tqc, "output_qubits": output_qubits}
