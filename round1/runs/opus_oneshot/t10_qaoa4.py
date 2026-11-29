from qiskit import QuantumCircuit


def build():
    gamma, beta = 0.4, 0.7
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
    qc = QuantumCircuit(4)
    qc.h(range(4))
    for i, j in edges:
        qc.rzz(2.0 * gamma, i, j)   # RZZ(t) = exp(-i t/2 ZZ)
    for i in range(4):
        qc.rx(2.0 * beta, i)        # RX(t) = exp(-i t/2 X)
    return qc
