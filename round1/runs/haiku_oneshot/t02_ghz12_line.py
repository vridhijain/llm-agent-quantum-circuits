from qiskit import QuantumCircuit


def build():
    # Bell pair on the centre (5,6), then the two halves are copied outwards
    # in parallel. Every CX acts on adjacent indices; the two-qubit depth is 6.
    qc = QuantumCircuit(12, name="t02_ghz12_line")
    qc.h(5)
    qc.cx(5, 6)      # layer 1
    qc.cx(5, 4)      # layer 2
    qc.cx(6, 7)      # layer 2
    qc.cx(4, 3)      # layer 3
    qc.cx(7, 8)      # layer 3
    qc.cx(3, 2)      # layer 4
    qc.cx(8, 9)      # layer 4
    qc.cx(2, 1)      # layer 5
    qc.cx(9, 10)     # layer 5
    qc.cx(1, 0)      # layer 6
    qc.cx(10, 11)    # layer 6
    return qc
