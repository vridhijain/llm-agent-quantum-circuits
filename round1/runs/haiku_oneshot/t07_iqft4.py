import math

from qiskit import QuantumCircuit


def build():
    # Inverse of the 4-qubit QFT: undo the swap layer first, then invert each
    # block (CP with negated angle, then H) in the reverse order.
    n = 4
    qc = QuantumCircuit(n, name="t07_iqft4")
    for i in range(n // 2):
        qc.swap(i, n - 1 - i)
    for j in range(n):
        for k in reversed(range(j)):
            qc.cp(-math.pi / 2 ** (j - k), k, j)
        qc.h(j)
    return qc
