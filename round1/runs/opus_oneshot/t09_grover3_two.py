from qiskit import QuantumCircuit


def build():
    qc = QuantumCircuit(3)
    qc.h(range(3))
    # oracle: flip phase of 5 (q2=1,q1=0,q0=1) and 6 (q2=1,q1=1,q0=0)
    # i.e. q2 AND (q0 XOR q1)
    qc.cx(0, 1)
    qc.cz(1, 2)
    qc.cx(0, 1)
    # diffusion (M=2, N=8: one iteration gives probability 1)
    qc.h(range(3))
    qc.x(range(3))
    qc.h(2)
    qc.ccx(0, 1, 2)
    qc.h(2)
    qc.x(range(3))
    qc.h(range(3))
    return qc
