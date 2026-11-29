import math
from qiskit import QuantumCircuit

MARKED = 11  # q3 q2 q1 q0 = 1 0 1 1


def _oracle(qc, n, marked):
    zeros = [i for i in range(n) if not (marked >> i) & 1]
    for q in zeros:
        qc.x(q)
    qc.mcp(math.pi, list(range(n - 1)), n - 1)
    for q in zeros:
        qc.x(q)


def _diffusion(qc, n):
    qc.h(range(n))
    qc.x(range(n))
    qc.mcp(math.pi, list(range(n - 1)), n - 1)
    qc.x(range(n))
    qc.h(range(n))


def build():
    n = 4
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for _ in range(3):  # optimal for N=16, M=1
        _oracle(qc, n, MARKED)
        _diffusion(qc, n)
    return qc
