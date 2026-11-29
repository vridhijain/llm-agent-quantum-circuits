import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.synthesis import TwoQubitBasisDecomposer
from qiskit.circuit.library import CZGate
from qiskit.quantum_info import Operator

INIT = [18, 32, 37, 30, 13, 31, 33, 12]   # logical i -> physical qubit at start
OPS = [['swap', 31, 32], ['zz', 18, 31], ['zz', 32, 33], ['zzswap', 31, 32], ['zz', 12, 13], ['swap', 12, 18], ['swap', 18, 31], ['swap', 32, 33], ['zzswap', 33, 37], ['zz', 31, 32], ['zz', 12, 13], ['swap', 12, 18], ['zzswap', 32, 33], ['zz', 12, 13], ['zzswap', 30, 31], ['zz', 18, 31], ['move', 12, 11], ['zz', 31, 32]]

_dec = TwoQubitBasisDecomposer(CZGate())

def _apply(qc, u, v, kind):
    s = QuantumCircuit(2)
    if kind in ('zz', 'zzswap'):
        s.rzz(1.0, 0, 1)      # exp(-i*0.5*ZZ)
    if kind in ('zzswap', 'swap'):
        s.swap(0, 1)
    qc.compose(_dec(Operator(s).data), qubits=[u, v], inplace=True)

def build():
    qc = QuantumCircuit(133)
    occ = {}
    for l, n in enumerate(INIT):
        occ[n] = l; qc.h(n)
    for op in OPS:
        kind, u, v = op[0], op[1], op[2]
        if kind in ('zz', 'zzswap'):
            _apply(qc, u, v, kind)
            if kind == 'zzswap':
                occ[u], occ[v] = occ[v], occ[u]
        elif kind == 'swap':
            _apply(qc, u, v, 'swap'); occ[u], occ[v] = occ[v], occ[u]
        elif kind == 'move':   # v is |0>
            qc.cx(u, v); qc.cx(v, u); occ[v] = occ.pop(u)
    outs = [None] * 8
    for n, l in occ.items():
        outs[l] = n; qc.rx(0.5, n)
    used = sorted({qc.find_bit(q).index for i in qc.data for q in i.qubits})
    mp = {p: i for i, p in enumerate(used)}
    sm = QuantumCircuit(len(used))
    for i in qc.data:
        sm.append(i.operation, [mp[qc.find_bit(q).index] for q in i.qubits])
    t = transpile(sm, basis_gates=['cz', 'rz', 'sx', 'x'], optimization_level=1, seed_transpiler=0)
    full = QuantumCircuit(133)
    full.compose(t, qubits=used, inplace=True)
    return {"circuit": full, "output_qubits": outs}
