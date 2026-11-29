import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
CUBE=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
G,B=0.5,0.25
def logical():
    qc=QuantumCircuit(8); qc.h(range(8))
    for a,b in CUBE: qc.rzz(2*G,a,b)
    qc.rx(2*B,range(8)); return qc
def target_state(): return Statevector(logical()).data
