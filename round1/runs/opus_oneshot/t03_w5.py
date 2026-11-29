import math
from qiskit import QuantumCircuit


def _w_line(n):
    # Excitation starts on qubit 0 and is split down the line:
    # step k keeps amplitude 1/sqrt(n) on qubit k, passes the rest to k+1.
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        theta = 2.0 * math.acos(1.0 / math.sqrt(n - k))
        qc.cry(theta, k, k + 1)
        qc.cx(k + 1, k)
    return qc


def build():
    return _w_line(5)
