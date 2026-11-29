import math
from qiskit import QuantumCircuit


def _qft(n, swaps=True):
    # F|j> = 1/sqrt(N) sum_k exp(+2 pi i j k / N) |k>  (little-endian)
    qc = QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(math.pi * 2.0 ** (k - j), k, j)
    if swaps:
        for i in range(n // 2):
            qc.swap(i, n - 1 - i)
    return qc


def build():
    return _qft(5, swaps=True)
