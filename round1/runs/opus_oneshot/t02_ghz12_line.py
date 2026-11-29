from qiskit import QuantumCircuit


def build():
    # Start in the middle (qubit 5) and grow the GHZ state outward in both
    # directions: 6 layers of nearest-neighbour CNOTs cover qubits 0..11.
    n = 12
    qc = QuantumCircuit(n)
    qc.h(5)
    qc.cx(5, 6)          # layer 1: {5,6}
    lo, hi = 5, 6
    while lo > 0 or hi < n - 1:   # layers 2..6
        if lo > 0:
            qc.cx(lo, lo - 1)
            lo -= 1
        if hi < n - 1:
            qc.cx(hi, hi + 1)
            hi += 1
    return qc
