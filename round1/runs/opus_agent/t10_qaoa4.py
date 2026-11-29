from qiskit import QuantumCircuit

GAMMA = 0.4
BETA = 0.7
EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]


def build():
    qc = QuantumCircuit(4)
    qc.h(range(4))
    for i, j in EDGES:
        qc.rzz(2 * GAMMA, i, j)  # exp(-i gamma Z_i Z_j)
    for q in range(4):
        qc.rx(2 * BETA, q)  # exp(-i beta X_q)
    return qc
