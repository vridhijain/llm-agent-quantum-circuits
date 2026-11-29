import numpy as np
from qiskit import QuantumCircuit, transpile

def build():
    g,b=0.4,0.7; qc=QuantumCircuit(4); qc.h(range(4))
    for i,j in [(0,1),(1,2),(2,3),(3,0),(0,2)]: qc.rzz(2*g,i,j)
    qc.rx(2*b,range(4)); return qc
