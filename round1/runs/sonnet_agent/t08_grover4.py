import numpy as np
from qiskit import QuantumCircuit
def build():
    n=4; qc=QuantumCircuit(n); qc.h(range(n))
    for _ in range(3):
        qc.x(2)                      # oracle for 1011: zero bit at qubit 2
        qc.h(3); qc.mcx([0,1,2],3); qc.h(3)
        qc.x(2)
        qc.h(range(n)); qc.x(range(n))   # diffusion
        qc.h(3); qc.mcx([0,1,2],3); qc.h(3)
        qc.x(range(n)); qc.h(range(n))
    return qc
