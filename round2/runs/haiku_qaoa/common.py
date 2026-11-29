import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino

GAMMA, BETA = -0.3, 0.35
E12 = [[0, 1], [0, 6], [0, 11], [1, 6], [1, 9], [2, 4], [2, 8], [2, 10], [3, 5], [3, 9], [3, 10], [4, 7], [4, 9], [5, 6], [5, 10], [7, 8], [7, 11], [8, 11]]
E20 = [[0, 3], [0, 4], [0, 17], [1, 10], [1, 13], [1, 18], [2, 5], [2, 6], [2, 11], [3, 8], [3, 15], [4, 6], [4, 12], [5, 12], [5, 17], [6, 10], [7, 11], [7, 14], [7, 16], [8, 15], [8, 18], [9, 10], [9, 14], [9, 19], [11, 16], [12, 19], [13, 15], [13, 18], [14, 16], [17, 19]]

_backend = FakeTorino()
TARGET = _backend.target
COUPLING = [tuple(e) for e in _backend.coupling_map.get_edges()]

def textbook(n, edges):
    qc = QuantumCircuit(n)
    qc.h(range(n))
    for i, j in edges:
        qc.rzz(2 * GAMMA, i, j)
    for i in range(n):
        qc.rx(2 * BETA, i)
    return qc

def ideal_state(n, edges):
    return Statevector(textbook(n, edges)).data

def inst_error(name, qargs):
    if name in ('rz', 'barrier', 'delay'):
        return 0.0
    if name not in TARGET:
        raise ValueError('non-ISA gate ' + name)
    p = TARGET[name].get(tuple(qargs))
    if p is None:
        raise ValueError('gate %s not on %s' % (name, qargs))
    return p.error or 0.0

def esp(qc, output_qubits):
    log = 0.0
    for ins in qc.data:
        op = ins.operation.name
        if op in ('barrier', 'delay'):
            continue
        qargs = [qc.find_bit(q).index for q in ins.qubits]
        e = inst_error(op, qargs)
        if e >= 1.0:
            return 0.0
        log += np.log1p(-e)
    for q in output_qubits:
        e = TARGET['measure'][(q,)].error
        log += np.log1p(-e)
    return float(np.exp(log))

def check_isa(qc):
    allowed = {'cz', 'rz', 'sx', 'x', 'id', 'barrier'}
    touched = set()
    for ins in qc.data:
        op = ins.operation.name
        assert op in allowed, op
        idx = [qc.find_bit(q).index for q in ins.qubits]
        touched.update(idx)
        if op == 'cz':
            assert tuple(idx) in COUPLING, idx
    return touched

def verify(qc, output_qubits, n, edges):
    touched = sorted(check_isa(qc) | set(output_qubits))
    assert len(touched) <= 24, len(touched)
    pos = {p: k for k, p in enumerate(touched)}
    sub = QuantumCircuit(len(touched))
    for ins in qc.data:
        if ins.operation.name == 'barrier':
            continue
        sub.append(ins.operation, [sub.qubits[pos[qc.find_bit(q).index]] for q in ins.qubits])
    act = Statevector(sub).data
    psi = ideal_state(n, edges)
    exp = np.zeros(2 ** len(touched), dtype=complex)
    out_c = [pos[p] for p in output_qubits]
    for idx in range(2 ** len(touched)):
        x = 0
        ok = True
        for k in range(len(touched)):
            bit = (idx >> k) & 1
            if k in out_c:
                x |= bit << out_c.index(k)
            elif bit:
                ok = False
                break
        if ok:
            exp[idx] = psi[x]
    fid = abs(np.vdot(exp, act)) ** 2
    return fid, len(touched)
