import numpy as np
from qiskit import QuantumCircuit, transpile

def oracle(qc,n,m):
    for i in range(n):
        if not (m>>i)&1: qc.x(i)
    qc.h(n-1); qc.mcx(list(range(n-1)),n-1); qc.h(n-1)
    for i in range(n):
        if not (m>>i)&1: qc.x(i)
def diffuser(qc,n):
    qc.h(range(n)); qc.x(range(n)); qc.h(n-1); qc.mcx(list(range(n-1)),n-1); qc.h(n-1); qc.x(range(n)); qc.h(range(n))
def build():
    n=3; qc=QuantumCircuit(n); qc.h(range(n))
    for _ in range(1):
        for m in [5, 6]: oracle(qc,n,m)
        diffuser(qc,n)
    return qc
