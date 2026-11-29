import math
from qiskit import QuantumCircuit


def build():
    n = 4
    f = QuantumCircuit(n)
    for j in reversed(range(n)):
        f.h(j)
        for k in reversed(range(j)):
            f.cp(math.pi / 2 ** (j - k), k, j)
    for i in range(n // 2):
        f.swap(i, n - 1 - i)
    return f.inverse()
