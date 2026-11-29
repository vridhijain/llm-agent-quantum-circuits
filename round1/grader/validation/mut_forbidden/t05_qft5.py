from qiskit import QuantumCircuit
from qiskit.circuit.library import QFTGate
# QFT
def build():
    qc=QuantumCircuit(5); qc.append(QFTGate(5),range(5)); return qc
