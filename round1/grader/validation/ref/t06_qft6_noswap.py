import numpy as np
from qiskit import QuantumCircuit, transpile

def build():
    n=6; qc=QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp(+np.pi/2**(j-k), k, j)
    pass
    return qc
