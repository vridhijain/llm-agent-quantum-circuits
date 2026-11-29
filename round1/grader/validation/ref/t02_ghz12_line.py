import numpy as np
from qiskit import QuantumCircuit, transpile

def build():
    qc=QuantumCircuit(12); qc.h(5); qc.cx(5,6)
    for s in range(1,6):
        qc.cx(5-s+1,5-s); 
        if 6+s<12: qc.cx(6+s-1,6+s)
    return qc
