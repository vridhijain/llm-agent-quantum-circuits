import math
from qiskit import QuantumCircuit


def build():
    n = 4
    qc = QuantumCircuit(n)
    qc.h(range(n))
    # marked |1011>: q0=1, q1=1, q2=0, q3=1
    for _ in range(3):  # sin^2(7*asin(1/4)) ~= 0.961
        # oracle: phase flip on |1011>
        qc.x(2)
        qc.mcp(math.pi, [0, 1, 2], 3)
        qc.x(2)
        # diffusion
        qc.h(range(n))
        qc.x(range(n))
        qc.mcp(math.pi, [0, 1, 2], 3)
        qc.x(range(n))
        qc.h(range(n))
    return qc
