from qiskit import QuantumCircuit

# Bell pair seeded at the centre (qubits 5,6); the GHZ block then grows by one
# qubit per side per layer. After 6 layers it covers qubits 0..11.
# Every gate is a CX on adjacent qubits; the longest dependency chain of CX
# gates has length 6.


def build():
    qc = QuantumCircuit(12)
    qc.h(5)
    qc.cx(5, 6)
    for k in range(5):
        qc.cx(5 - k, 4 - k)  # left front: layers 2..6
        qc.cx(6 + k, 7 + k)  # right front: layers 2..6
    return qc
