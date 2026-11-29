import math
from qiskit import QuantumCircuit


def _phase_flip(qc, n, marked):
    zeros = [i for i in range(n) if not (marked >> i) & 1]
    for q in zeros:
        qc.x(q)
    qc.mcp(math.pi, list(range(n - 1)), n - 1)
    for q in zeros:
        qc.x(q)


def build():
    n = 3
    qc = QuantumCircuit(n)
    qc.h(range(n))
    # Oracle: phase flip on |5> and |6>
    for m in (5, 6):
        _phase_flip(qc, n, m)
    # Diffusion
    qc.h(range(n))
    qc.x(range(n))
    qc.mcp(math.pi, list(range(n - 1)), n - 1)
    qc.x(range(n))
    qc.h(range(n))
    # N=8, M=2: one iteration rotates exactly onto the marked subspace
    return qc
