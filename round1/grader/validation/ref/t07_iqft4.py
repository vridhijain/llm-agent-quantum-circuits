import numpy as np
from qiskit import QuantumCircuit, transpile
def build():
    qc=QuantumCircuit(4)
    for j in reversed(range(4)):
        qc.h(j)
        for k in reversed(range(j)): qc.cp(np.pi/2**(j-k),k,j)
    for i in range(2): qc.swap(i,3-i)
    return qc.inverse()
