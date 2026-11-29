from qiskit import QuantumCircuit


def _oracle(qc):
    # Phase flip on |1011> (qubit3 qubit2 qubit1 qubit0).
    qc.x(2)
    qc.h(3)
    qc.mcx([0, 1, 2], 3)
    qc.h(3)
    qc.x(2)


def _diffusion(qc):
    for q in range(4):
        qc.h(q)
    for q in range(4):
        qc.x(q)
    qc.h(3)
    qc.mcx([0, 1, 2], 3)
    qc.h(3)
    for q in range(4):
        qc.x(q)
    for q in range(4):
        qc.h(q)


def build():
    qc = QuantumCircuit(4, name="t08_grover4")
    for q in range(4):
        qc.h(q)
    # Optimal iteration count for N=16, M=1 is 3; success probability ~0.962.
    for _ in range(3):
        _oracle(qc)
        _diffusion(qc)
    return qc
