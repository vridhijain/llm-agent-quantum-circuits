import math

from qiskit import QuantumCircuit

N = 5


def build():
    qc = QuantumCircuit(N)
    for j in reversed(range(N)):
        qc.h(j)
        for k in range(j):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    for i in range(N // 2):
        qc.swap(i, N - 1 - i)
    return qc
