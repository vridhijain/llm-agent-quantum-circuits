from qiskit import QuantumCircuit
def build():
    qc=QuantumCircuit(3); qc.h(range(3))
    # oracle: phase flip when q2=1 and q0^q1=1  (5=101, 6=110)
    qc.cx(0,1); qc.cz(1,2); qc.cx(0,1)
    # diffusion
    qc.h(range(3)); qc.x(range(3))
    qc.h(2); qc.ccx(0,1,2); qc.h(2)
    qc.x(range(3)); qc.h(range(3))
    return qc
