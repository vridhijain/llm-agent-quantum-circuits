import numpy as np
from qiskit import QuantumCircuit, transpile
def build():
    qc=QuantumCircuit(12); qc.h(0)
    for i in range(11): qc.cx(i,i+1)
    return qc
