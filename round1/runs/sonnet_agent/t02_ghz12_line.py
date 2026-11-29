from qiskit import QuantumCircuit
def build():
    # center-out doubling on a line: depth 6 (1 + 5 layers... uses center at 5/6)
    qc=QuantumCircuit(12); qc.h(5)
    qc.cx(5,6)            # layer1: 5,6
    qc.cx(5,4); qc.cx(6,7)  # layer2
    qc.cx(4,3); qc.cx(7,8)  # layer3
    qc.cx(3,2); qc.cx(8,9)  # layer4
    qc.cx(2,1); qc.cx(9,10) # layer5
    qc.cx(1,0); qc.cx(10,11) # layer6
    return qc
