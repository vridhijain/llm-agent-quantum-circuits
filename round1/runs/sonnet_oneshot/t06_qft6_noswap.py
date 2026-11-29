import math
from qiskit import QuantumCircuit


def build():
    # F = R * core (core = H/CP cascade), so R * F = core: no swaps needed.
    n = 6
    qc = QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    return qc
