"""QAOA p=1 MaxCut (n=20, 3-regular) prepared on FakeTorino.

The logical circuit (H layer, rzz(-0.6) per edge, rx(0.7) per qubit) is placed by an initial layout
chosen with simulated annealing over the FakeTorino calibration data, then routed and optimized by
transpile(optimization_level=3) with a fixed seed. Touched qubits are kept at or below 24.
"""
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

N = 20
GAMMA, BETA = -0.3, 0.35
EDGES = [[0, 3], [0, 4], [0, 17], [1, 10], [1, 13], [1, 18], [2, 5], [2, 6], [2, 11], [3, 8], [3, 15], [4, 6], [4, 12], [5, 12], [5, 17], [6, 10], [7, 11], [7, 14], [7, 16], [8, 15], [8, 18], [9, 10], [9, 14], [9, 19], [11, 16], [12, 19], [13, 15], [13, 18], [14, 16], [17, 19]]
LAYOUT = [30, 51, 49, 31, 29, 48, 28, 70, 18, 67, 50, 69, 47, 52, 68, 32, 71, 36, 37, 75]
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
