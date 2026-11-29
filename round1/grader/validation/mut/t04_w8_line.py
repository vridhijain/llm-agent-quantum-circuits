import numpy as np
from qiskit import QuantumCircuit, transpile
def build():
    qc=QuantumCircuit(8); qc.x(0)
    for k in range(7):
        th=2*np.arccos(np.sqrt(1/(8-k)))
        qc.cry(th,0 if k else 0,k+1) if k==0 else qc.cry(th,k,k+1); qc.cx(k+1,k)
    qc.cx(0,3); qc.cx(0,3)
    return qc
