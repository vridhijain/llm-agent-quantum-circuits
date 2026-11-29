import numpy as np
from qiskit import QuantumCircuit, transpile

def build():
    n=5; qc=QuantumCircuit(n); qc.x(0)
    for k in range(n-1):
        th=2*np.arccos(np.sqrt(1/(n-k)))
        qc.cry(th,k,k+1); qc.cx(k+1,k)
    return qc
