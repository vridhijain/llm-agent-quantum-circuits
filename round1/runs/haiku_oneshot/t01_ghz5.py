from qiskit import QuantumCircuit


def build():
    qc = QuantumCircuit(5, name="t01_ghz5")
    qc.h(0)
    for i in range(4):
        qc.cx(i, i + 1)
    return qc
