from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino


def build():
    # Logical 8-qubit GHZ, then let the Qiskit transpiler (level 3, noise-aware
    # layout and routing) map it onto FakeTorino in the cz/rz/sx/x basis.
    backend = FakeTorino()
    logical = QuantumCircuit(8, name="t11_hw_ghz8")
    logical.h(0)
    for i in range(7):
        logical.cx(i, i + 1)
    tqc = transpile(
        logical,
        backend=backend,
        optimization_level=3,
        seed_transpiler=7,
    )
    final = tqc.layout.final_index_layout()
    output_qubits = [int(p) for p in final[:8]]
    return {"circuit": tqc, "output_qubits": output_qubits}
