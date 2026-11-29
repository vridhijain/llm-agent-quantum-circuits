import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino
GAMMA, BETA = -0.3, 0.35
E12 = [[0, 1], [0, 6], [0, 11], [1, 6], [1, 9], [2, 4], [2, 8], [2, 10], [3, 5], [3, 9], [3, 10], [4, 7], [4, 9], [5, 6], [5, 10], [7, 8], [7, 11], [8, 11]]
E20 = [[0, 3], [0, 4], [0, 17], [1, 10], [1, 13], [1, 18], [2, 5], [2, 6], [2, 11], [3, 8], [3, 15], [4, 6], [4, 12], [5, 12], [5, 17], [6, 10], [7, 11], [7, 14], [7, 16], [8, 15], [8, 18], [9, 10], [9, 14], [9, 19], [11, 16], [12, 19], [13, 15], [13, 18], [14, 16], [17, 19]]
_B = None
def backend():
    global _B
    if _B is None: _B = FakeTorino()
    return _B
def textbook(n, E):
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for i, j in E: qc.rzz(2*GAMMA, i, j)
    for i in range(n): qc.rx(2*BETA, i)
    return qc
def target_state(n, E):
    return Statevector(textbook(n, E))
def esp(qc, outq):
    t = backend().target
    p = 1.0
    for ins in qc.data:
        name = ins.operation.name
        qs = tuple(qc.find_bit(q).index for q in ins.qubits)
        if name in ('barrier',): continue
        if name not in ('cz','rz','sx','x','id'): raise ValueError(name)
        e = t[name][qs].error or 0.0
        p *= 1 - e
    for q in outq: p *= 1 - t['measure'][(q,)].error
    return p
def check(qc, outq, n, E):
    t = backend().target
    cm = set(tuple(e) for e in t['cz'].keys())
    touched = set()
    for ins in qc.data:
        name = ins.operation.name
        qs = tuple(qc.find_bit(q).index for q in ins.qubits)
        assert name in ('cz','rz','sx','x','id'), name
        if name == 'cz': assert qs in cm, qs
        if name != 'id': touched |= set(qs)
    touched |= set(outq)
    touched = sorted(touched)
    assert len(touched) <= 24, len(touched)
    idx = {q: k for k, q in enumerate(touched)}
    # compact: logical qubits first
    order = list(outq) + [q for q in touched if q not in outq]
    pos = {q: k for k, q in enumerate(order)}
    m = len(order)
    c = QuantumCircuit(m)
    for ins in qc.data:
        if ins.operation.name == 'id': continue
        c.append(ins.operation, [pos[qc.find_bit(q).index] for q in ins.qubits])
    sv = Statevector(c).data
    tgt = target_state(n, E).data
    # ancillas (indices >= n) must be 0 -> amplitudes with high bits 0
    amp = sv[:2**n]
    f = abs(np.vdot(tgt, amp))**2
    return f, len(touched)
def baseline(n, E, seeds=20):
    best = None
    for s in range(seeds):
        tq = transpile(textbook(n, E), backend(), optimization_level=3, seed_transpiler=s)
        L = tq.layout.final_index_layout()
        p = esp(tq, L)
        cz = tq.count_ops().get('cz', 0)
        if best is None or p > best[0]: best = (p, s, cz)
    return best
