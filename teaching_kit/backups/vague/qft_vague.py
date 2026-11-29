import math
from qiskit import QuantumCircuit


def build():
    n = 5
    qc = QuantumCircuit(n, name="QFT5")
    for j in range(n - 1, -1, -1):
        qc.h(j)
        for k in range(j - 1, -1, -1):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    return qc
