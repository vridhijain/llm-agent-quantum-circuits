import math
from qiskit import QuantumCircuit


def build():
    n = 5
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        # excitation on qubit k stays with prob 1/(n-k), moves on otherwise
        theta = 2 * math.acos(math.sqrt(1.0 / (n - k)))
        qc.cry(theta, k, k + 1)
        qc.cx(k + 1, k)
    return qc
