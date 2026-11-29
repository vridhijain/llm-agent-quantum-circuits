from qiskit import QuantumCircuit


def build():
    n = 3
    qc = QuantumCircuit(n)
    qc.h(range(n))
    # oracle: flip phase when q2 AND (q0 xor q1)  -> states 5 (101), 6 (110)
    qc.cx(0, 1)
    qc.cz(2, 1)
    qc.cx(0, 1)
    # diffusion (one iteration is exact for M=2, N=8)
    qc.h(range(n))
    qc.x(range(n))
    qc.h(2)
    qc.ccx(0, 1, 2)
    qc.h(2)
    qc.x(range(n))
    qc.h(range(n))
    return qc
