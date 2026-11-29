from qiskit import QuantumCircuit


def _oracle(qc):
    # Marked states 5 = 101 and 6 = 110 both have q2 = 1 and q1 XOR q0 = 1.
    # CX(0,1) turns q1 into q1 XOR q0, then CZ(1,2) flags exactly those states.
    qc.cx(0, 1)
    qc.cz(1, 2)
    qc.cx(0, 1)


def _diffusion(qc):
    for q in range(3):
        qc.h(q)
    for q in range(3):
        qc.x(q)
    qc.h(2)
    qc.ccx(0, 1, 2)
    qc.h(2)
    for q in range(3):
        qc.x(q)
    for q in range(3):
        qc.h(q)


def build():
    qc = QuantumCircuit(3, name="t09_grover3_two")
    for q in range(3):
        qc.h(q)
    # With M=2, N=8 a single iteration gives success probability exactly 1.
    _oracle(qc)
    _diffusion(qc)
    return qc
