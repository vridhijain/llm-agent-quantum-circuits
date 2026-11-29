import math

from qiskit import QuantumCircuit


def _qft_blocks(qc, n):
    # Textbook QFT with positive phase sign, leaving the output bit-reversed.
    for j in reversed(range(n)):
        qc.h(j)
        for k in range(j):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    return qc


def build():
    n = 5
    qc = QuantumCircuit(n, name="t05_qft5")
    _qft_blocks(qc, n)
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    return qc
