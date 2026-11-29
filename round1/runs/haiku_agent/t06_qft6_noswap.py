import math

from qiskit import QuantumCircuit

N = 6


def build():
    # Same H + controlled-phase network as the QFT, without the final swap layer.
    qc = QuantumCircuit(N)
    for j in reversed(range(N)):
        qc.h(j)
        for k in range(j):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    return qc
