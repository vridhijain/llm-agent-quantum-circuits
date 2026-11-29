import math, numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

EDGES = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]

def qaoa8():
    qc = QuantumCircuit(8)
    qc.h(range(8))
    g, b = 0.5, 0.25
    for i, j in EDGES:
        qc.rzz(2 * g, i, j)
    for i in range(8):
        qc.rx(2 * b, i)
    return qc

def w8():
    n = 8
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        th = 2 * math.acos(math.sqrt(1 / (n - k)))
        qc.cry(th, k, k + 1)
        qc.cx(k + 1, k)
    return qc

def qaoa_psi():
    return Statevector(qaoa8()).data

def w_psi():
    psi = np.zeros(256, dtype=complex)
    for k in range(8):
        psi[1 << k] = 1 / math.sqrt(8)
    return psi
