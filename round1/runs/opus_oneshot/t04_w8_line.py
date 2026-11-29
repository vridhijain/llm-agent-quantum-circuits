import math
from qiskit import QuantumCircuit


def build():
    # Linear W-state cascade; every 2-qubit gate acts on (k, k+1).
    n = 8
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        theta = 2.0 * math.acos(1.0 / math.sqrt(n - k))
        qc.cry(theta, k, k + 1)   # |1_k 0_{k+1}> -> cos|10> + sin|11>
        qc.cx(k + 1, k)           # |1_k 1_{k+1}> -> |0_k 1_{k+1}>
    return qc
