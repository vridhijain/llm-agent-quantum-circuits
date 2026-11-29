import math
from qiskit import QuantumCircuit

# Chosen via exhaustive search over all connected 8-qubit subgraphs of FakeTorino's coupling
# map, maximising prod(1-err) for 7 CZ (spanning tree) + 15 SX (root needs 1 SX, others 2).
ROOT = 37
# (parent, child) in BFS order from ROOT; all are FakeTorino coupling-map edges.
TREE = [(37, 33), (33, 32), (32, 31), (31, 18), (18, 12), (12, 11), (11, 10)]


def _h(qc, q):
    # H = Rz(pi/2) SX Rz(pi/2) up to global phase
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)


def build():
    qc = QuantumCircuit(133)
    _h(qc, ROOT)
    for p, c in TREE:
        # CX(p, c) = H_c CZ(p, c) H_c
        _h(qc, c)
        qc.cz(p, c)
        _h(qc, c)
    phys = [ROOT] + [c for _, c in TREE]
    return {"circuit": qc, "output_qubits": phys}
