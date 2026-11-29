"""QAOA p=1 MaxCut (n=12, 3-regular) prepared on FakeTorino.

Physical schedule found by a beam search over swap/move routing on a 14-qubit heavy-hex region.
Logical zz terms are applied as rzz on coupling-map edges, with SWAP/moves inserted where needed.
build() transpiles the schedule to the FakeTorino basis (cz, rz, sx, x) with a fixed seed.
"""
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.circuit import QuantumCircuit as _Small
from qiskit.circuit.library import RZZGate, SwapGate
from qiskit.quantum_info import Operator
from qiskit_ibm_runtime.fake_provider import FakeTorino

GAMMA, BETA = -0.3, 0.35
INIT = [32, 47, 31, 49, 51, 36, 29, 33, 18, 37, 48, 30]
OPS = [('move', 37, 52), ('zzswap', 51, 52), ('zz', 31, 18), ('swap', 31, 32), ('zzswap', 30, 31), ('swap', 32, 33), ('zz', 36, 48), ('zzswap', 48, 49), ('move', 49, 50), ('swap', 50, 51), ('move', 50, 49), ('move', 33, 37), ('zzswap', 37, 52), ('zz', 48, 36), ('zzswap', 48, 49), ('zzswap', 47, 48), ('zz', 36, 29), ('swap', 36, 48), ('zz', 32, 31), ('zzswap', 18, 31), ('zz', 32, 31), ('move', 32, 33), ('move', 31, 32), ('zz', 36, 29), ('zzswap', 29, 30), ('zz', 29, 36), ('zz', 52, 51), ('zz', 37, 33)]
FINAL = [29, 36, 52, 49, 37, 48, 30, 33, 32, 47, 51, 18]
SEED = 0


def _move_matrix():
    q = _Small(2)
    q.cx(0, 1)
    q.cx(1, 0)
    return Operator(q).data


def build():
    qc = QuantumCircuit(133)
    for p in INIT:
        qc.h(p)
    for kind, a, b in OPS:
        if kind == "zz":
            qc.rzz(2 * GAMMA, a, b)
        elif kind == "swap":
            qc.swap(a, b)
        elif kind == "move":
            qc.unitary(_move_matrix(), [a, b])
        elif kind == "zzswap":
            m = Operator(SwapGate()).data @ Operator(RZZGate(2 * GAMMA)).data
            qc.unitary(m, [a, b])
    for p in FINAL:
        qc.rx(2 * BETA, p)
    t = transpile(qc, FakeTorino(), initial_layout=list(range(133)),
                  optimization_level=3, seed_transpiler=SEED)
    return {"circuit": t, "output_qubits": list(FINAL)}
