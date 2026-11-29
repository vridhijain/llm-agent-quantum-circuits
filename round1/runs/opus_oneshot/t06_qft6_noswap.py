import math
from qiskit import QuantumCircuit


def build():
    # QFT core without the final swap layer: F = R * C, so R * F = C.
    n = 6
    qc = QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(math.pi * 2.0 ** (k - j), k, j)
    return qc
