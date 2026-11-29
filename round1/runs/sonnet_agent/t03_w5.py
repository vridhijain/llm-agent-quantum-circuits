import numpy as np
from qiskit import QuantumCircuit
def build():
    n=5; qc=QuantumCircuit(n); qc.x(0)
    # move amplitude along chain: qubit i holds excitation, split off to i+1
    for i in range(n-1):
        p=(n-i-1)/(n-i)
        th=2*np.arcsin(np.sqrt(p))
        qc.cry(th,i,i+1)   # i+1 gets excited with prob p (given i excited)
        qc.cx(i+1,i)       # clear i if i+1 excited
    return qc
