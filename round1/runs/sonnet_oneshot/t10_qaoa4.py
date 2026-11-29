from qiskit import QuantumCircuit


def build():
    gamma, beta = 0.4, 0.7
    edges = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
    qc = QuantumCircuit(4)
    qc.h(range(4))
    for i, j in edges:
        qc.rzz(2 * gamma, i, j)
    for i in range(4):
        qc.rx(2 * beta, i)
    return qc
