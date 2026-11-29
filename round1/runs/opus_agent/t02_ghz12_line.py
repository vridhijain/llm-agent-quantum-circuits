from qiskit import QuantumCircuit


def build():
    # Start in the middle (qubit 5) and spread outward in both directions.
    # 2-qubit layers: (5,6) | (5,4),(6,7) | (4,3),(7,8) | (3,2),(8,9) | (2,1),(9,10) | (1,0),(10,11)
    qc = QuantumCircuit(12)
    qc.h(5)
    qc.cx(5, 6)
    left, right = 5, 6
    while left > 0 or right < 11:
        if left > 0:
            qc.cx(left, left - 1)
            left -= 1
        if right < 11:
            qc.cx(right, right + 1)
            right += 1
    return qc
