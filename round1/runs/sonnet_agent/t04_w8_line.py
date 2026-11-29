import numpy as np
from qiskit import QuantumCircuit
def build():
    n=8; qc=QuantumCircuit(n); qc.x(0)
    for i in range(n-1):
        p=(n-i-1)/(n-i); th=2*np.arcsin(np.sqrt(p))
        # cry decomposed: ry(th/2) cx ry(-th/2) cx
        qc.ry(th/2,i+1); qc.cx(i,i+1); qc.ry(-th/2,i+1); qc.cx(i,i+1)
        qc.cx(i+1,i)
    return qc
