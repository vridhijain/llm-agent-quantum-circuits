import math
from qiskit import QuantumCircuit


def build():
    # Linear W-state cascade using only nearest-neighbour 2-qubit gates.
    n = 8
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        theta = 2 * math.acos(math.sqrt(1.0 / (n - k)))
        qc.cry(theta, k, k + 1)
        qc.cx(k + 1, k)
    return qc
