import math

from qiskit import QuantumCircuit

N = 4


def build():
    # Inverse of the N=4 QFT (with swaps): swaps first, then each block
    # (H on j, controlled phases from k<j) reversed with negated angles.
    qc = QuantumCircuit(N)
    for i in range(N // 2):
        qc.swap(i, N - 1 - i)
    for j in range(N):
        for k in reversed(range(j)):
            qc.cp(-math.pi / 2 ** (j - k), k, j)
        qc.h(j)
    return qc
