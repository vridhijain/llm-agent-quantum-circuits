import numpy as np
from qiskit import QuantumCircuit
def build():
    n=4; qc=QuantumCircuit(n)
    for i in range(n//2): qc.swap(i,n-1-i)
    for j in range(n):
        for k in range(j):
            qc.cp(-np.pi/2**(j-k),k,j)
        qc.h(j)
    return qc
