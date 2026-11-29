from qiskit import QuantumCircuit


def build():
    qc = QuantumCircuit(12)
    # centre-out expansion on a line: 2q depth = 6
    qc.h(5)
    qc.cx(5, 6)
    for k in range(1, 5):
        qc.cx(6 - k, 5 - k)   # leftwards: (5,4),(4,3),(3,2),(2,1),(1,0)
        qc.cx(5 + k, 6 + k)   # rightwards: (6,7),(7,8),(8,9),(9,10),(10,11)
    qc.cx(1, 0)
    qc.cx(10, 11)
    return qc
