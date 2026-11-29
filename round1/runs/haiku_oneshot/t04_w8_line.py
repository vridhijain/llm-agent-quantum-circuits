import math

from qiskit import QuantumCircuit


def build():
    # Same excitation-sharing construction as the 5-qubit W state, using only
    # CRY and CX on adjacent pairs (i, i+1).
    n = 8
    qc = QuantumCircuit(n, name="t04_w8_line")
    qc.x(0)
    for i in range(n - 1):
        m = n - i
        theta = 2 * math.acos(1 / math.sqrt(m))
        qc.cry(theta, i, i + 1)
        qc.cx(i + 1, i)
    return qc
