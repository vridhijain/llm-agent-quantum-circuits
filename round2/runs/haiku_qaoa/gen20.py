import sys, pickle
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
e, layout = pickle.load(open('/home/claude/scale/runs/haiku_qaoa/sa20_1.pkl', 'rb'))
src = '''"""QAOA p=1 MaxCut (n=20, 3-regular) prepared on FakeTorino.

The logical circuit (H layer, rzz(-0.6) per edge, rx(0.7) per qubit) is placed by an initial layout
chosen with simulated annealing over the FakeTorino calibration data, then routed and optimized by
transpile(optimization_level=3) with a fixed seed. Touched qubits are kept at or below 24.
"""
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

N = 20
GAMMA, BETA = -0.3, 0.35
EDGES = %r
LAYOUT = %r
SEED = 0


def build():
    qc = QuantumCircuit(N)
    qc.h(range(N))
    for i, j in EDGES:
        qc.rzz(2 * GAMMA, i, j)
    for i in range(N):
        qc.rx(2 * BETA, i)
    t = transpile(qc, FakeTorino(), initial_layout=LAYOUT, optimization_level=3, seed_transpiler=SEED)
    final = t.layout.final_index_layout(filter_ancillas=True)[:N]
    return {"circuit": t, "output_qubits": [int(p) for p in final]}
''' % (__import__('common').E20, list(layout))
open('/home/claude/scale/runs/haiku_qaoa/qaoa20_chip.py', 'w').write(src)
print('written')
