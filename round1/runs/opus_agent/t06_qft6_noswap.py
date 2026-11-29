import math
from qiskit import QuantumCircuit


def build():
    # QFT on 6 qubits with the final bit-reversal swap layer omitted (U = R . F).
    n = 6
    qc = QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(math.pi / 2 ** (j - k), k, j)
    return qc
