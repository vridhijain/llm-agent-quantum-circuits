import math, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector

NODES = [18, 28, 29, 30, 31, 32, 33, 37]   # logical i -> physical NODES[i]
STEPS = [(28, 29, 'spine'), (29, 30, 'spine'), (30, 31, 'spine'), (31, 18, 'leaf'),
         (31, 32, 'spine'), (32, 33, 'spine'), (33, 37, 'leaf')]

def _small():
    idx = {q: i for i, q in enumerate(NODES)}
    qc = QuantumCircuit(8)
    m = 8
    first = True
    for P, C, kind in STEPS:
        p, c = idx[P], idx[C]
        a = math.asin(math.sqrt(1 - 1 / m)) if kind == 'spine' else math.asin(math.sqrt(1 / m))
        if first:
            qc.x(p); qc.ry(2 * a, c); qc.h(p); qc.cz(c, p); qc.h(p); first = False
        else:
            qc.ry(a, c); qc.cz(p, c); qc.ry(-a, c)
            qc.h(p); qc.cz(c, p); qc.h(p)
        m -= 1
    sv = Statevector(qc).data
    amps = [sv[1 << i] for i in range(8)]
    for i in range(8):
        qc.rz(-np.angle(amps[i] / amps[0] * abs(amps[0]) / abs(amps[i])), i)
    return qc

def build():
    t = transpile(_small(), basis_gates=['cz', 'rz', 'sx', 'x'], optimization_level=3, seed_transpiler=0)
    full = QuantumCircuit(133)
    full.compose(t, qubits=list(NODES), inplace=True)
    return {"circuit": full, "output_qubits": list(NODES)}
