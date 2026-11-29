from qiskit import QuantumCircuit


def build():
    n = 4
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for _ in range(3):
        # oracle: phase flip on |1011> (qubit2 is 0)
        qc.x(2)
        qc.h(3)
        qc.mcx([0, 1, 2], 3)
        qc.h(3)
        qc.x(2)
        # diffusion
        qc.h(range(n))
        qc.x(range(n))
        qc.h(3)
        qc.mcx([0, 1, 2], 3)
        qc.h(3)
        qc.x(range(n))
        qc.h(range(n))
    return qc
