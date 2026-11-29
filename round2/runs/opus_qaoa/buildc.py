from common import *
from qiskit import QuantumCircuit, transpile
def forward(seq, layout, endpar, nodes, opt=3):
    qc = QuantumCircuit(133)
    for q, p in zip(nodes, endpar):
        if p: qc.h(q)
    for (c, t, newp) in reversed(seq):
        if newp: qc.rz(2*GAMMA, t)
        qc.cx(c, t)
    for q in layout: qc.rx(2*BETA, q)
    tq = transpile(qc, backend(), initial_layout=list(range(133)), optimization_level=opt, seed_transpiler=1)
    return tq
