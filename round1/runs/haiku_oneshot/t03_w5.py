import math

from qiskit import QuantumCircuit


def _w_state(n):
    # Excitation starts on qubit 0 and is shared down the line. Step i keeps
    # amplitude 1/sqrt(n-i) on qubit i and moves sqrt((n-i-1)/(n-i)) to qubit i+1.
    qc = QuantumCircuit(n)
    qc.x(0)
    for i in range(n - 1):
        m = n - i
        theta = 2 * math.acos(1 / math.sqrt(m))
        qc.cry(theta, i, i + 1)
        qc.cx(i + 1, i)
    return qc


def build():
    return _w_state(5)
