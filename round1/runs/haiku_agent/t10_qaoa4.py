from qiskit import QuantumCircuit

N = 4
GAMMA = 0.4
BETA = 0.7
E = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]


def build():
    qc = QuantumCircuit(N)
    qc.h(range(N))
    # exp(-i gamma Z_i Z_j) = RZZ(2 gamma)
    for i, j in E:
        qc.rzz(2 * GAMMA, i, j)
    # exp(-i beta X_i) = RX(2 beta)
    for i in range(N):
        qc.rx(2 * BETA, i)
    return qc
