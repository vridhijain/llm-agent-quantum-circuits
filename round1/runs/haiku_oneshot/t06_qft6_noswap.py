import math

from qiskit import QuantumCircuit


def build():
    # The QFT blocks alone (no final swap layer) equal R.F, since the swap
    # layer is the reversal R and R is its own inverse.
    n = 6
    qc = QuantumCircuit(n, name="t06_qft6_noswap")
    for j in reversed(range(n)):
        qc.h(j)
        for k in range(j):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    return qc
