import sys, pickle
sys.path.insert(0, '/home/claude/scale/runs/haiku_qaoa')
e, s, ops, pos = pickle.load(open('/home/claude/scale/runs/haiku_qaoa/best12_2.pkl', 'rb'))
init = [o for o in ops if o[0] == 'init'][0][1]
rest = [tuple(o) for o in ops if o[0] != 'init']
src = '''"""QAOA p=1 MaxCut (n=12, 3-regular) prepared on FakeTorino.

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
INIT = %r
OPS = %r
FINAL = %r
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
''' % (list(init), [tuple(o) for o in rest], list(pos))
open('/home/claude/scale/runs/haiku_qaoa/qaoa12_chip.py', 'w').write(src)
print('written', len(rest), 'ops')
