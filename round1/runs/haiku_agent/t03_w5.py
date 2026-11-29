import math

from qiskit import QuantumCircuit

N = 5


def build():
    qc = QuantumCircuit(N)
    qc.x(0)
    # Excitation is split step by step: at step i a fraction 1/(N-i) of the
    # amplitude stays on qubit i and the rest moves to qubit i+1.
    for i in range(N - 1):
        theta = 2 * math.acos(1 / math.sqrt(N - i))
        qc.cry(theta, i, i + 1)
        qc.cx(i + 1, i)
    return qc
