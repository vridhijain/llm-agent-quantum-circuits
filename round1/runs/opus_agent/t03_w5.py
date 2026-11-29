import math
from qiskit import QuantumCircuit


def build():
    # Linear W-state cascade: excitation starts on qubit 0 and is split down the chain.
    n = 5
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        # keep amplitude sqrt(1/(n-k)) on qubit k, pass the rest to qubit k+1
        theta = 2 * math.acos(math.sqrt(1.0 / (n - k)))
        qc.cry(theta, k, k + 1)
        qc.cx(k + 1, k)
    return qc
