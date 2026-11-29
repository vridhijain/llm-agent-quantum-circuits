import numpy as np
from qiskit import QuantumCircuit, transpile
def build():
    qc=QuantumCircuit(5); qc.h(0)
    for i in range(3): qc.cx(i,i+1)
    return qc
