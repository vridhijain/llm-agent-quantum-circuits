import numpy as np
from qiskit import QuantumCircuit
from qiskit.synthesis import OneQubitEulerDecomposer
from common import GAMMA, BETA
DEC = OneQubitEulerDecomposer(basis='ZSX')
Hm = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
def rz(t): return np.diag([np.exp(-1j*t/2), np.exp(1j*t/2)])
def rx(t): return np.array([[np.cos(t/2), -1j*np.sin(t/2)], [-1j*np.sin(t/2), np.cos(t/2)]])
SXm = np.array([[1+1j, 1-1j], [1-1j, 1+1j]]) / 2

def emit_u(qc, U, q):
    c = DEC(U)
    for ins in c.data:
        nm = ins.operation.name
        if nm == 'rz':
            th = float(ins.operation.params[0])
            if abs(np.angle(np.exp(1j*th))) > 1e-12: qc.rz(th, q)
        elif nm in ('sx', 'x'): getattr(qc, nm)(q)
        else: raise ValueError(nm)

def prep_from_zero(qc, U, q):
    """emit gates V with V|0> = U|0> up to global phase, minimal sx."""
    psi = U[:, 0]
    a, b = abs(psi[0]), abs(psi[1])
    if b < 1e-9:
        return  # |0>
    if a < 1e-9:
        qc.x(q); return
    if abs(a - b) < 1e-9:
        # sx|0> = (|0> - i|1>)/sqrt2 ; then rz(phi) -> relative phase
        rel = np.angle(psi[1] / psi[0])  # want e^{i rel}
        # rz(t) sx |0> -> relative phase = -pi/2 + t
        t = rel + np.pi/2
        qc.sx(q)
        if abs(np.angle(np.exp(1j*t))) > 1e-12: qc.rz(t, q)
        return
    emit_u(qc, U, q)

def to_zero(qc, U, q):
    """last block U on a qubit that must end in |0>; state before is phi = U^dag|0>. emit V with V phi ~ |0>."""
    phi = U.conj().T[:, 0]
    # V = W^dag where W|0> = phi
    a, b = abs(phi[0]), abs(phi[1])
    if b < 1e-9: return
    if a < 1e-9: qc.x(q); return
    if abs(a - b) < 1e-9:
        rel = np.angle(phi[1] / phi[0]); t = rel + np.pi/2
        # W = rz(t) sx ; W^dag = sxdg rz(-t); sxdg = rz(pi) sx rz(pi) up to phase? use x*sx: sxdg = sx * x (up to phase)
        if abs(np.angle(np.exp(1j*t))) > 1e-12: qc.rz(-t, q)
        # sxdg ~ rz(pi) sx rz(pi)
        qc.rz(np.pi, q); qc.sx(q); qc.rz(np.pi, q)
        return
    emit_u(qc, U, q)

def assemble(seq, layout, endpar, nodes, nq=133):
    """seq: reverse-view list of (c,t,newp). endpar: reverse-end parities aligned with nodes."""
    ops = []
    for q, p in zip(nodes, endpar):
        if p: ops.append(('u', q, Hm))
    for (c, t, newp) in reversed(seq):
        if newp: ops.append(('u', t, rz(2*GAMMA)))
        ops.append(('u', t, Hm)); ops.append(('cz', c, t)); ops.append(('u', t, Hm))
    for q in layout: ops.append(('u', q, rx(2*BETA)))
    touched = set(nodes)
    cur = {q: np.eye(2, dtype=complex) for q in touched}
    started = {q: False for q in touched}
    qc = QuantumCircuit(nq)
    def flush(q, final=False):
        U = cur[q]
        if not started[q]:
            if not final or True:
                prep_from_zero(qc, U, q) if not final else None
        cur[q] = np.eye(2, dtype=complex)
    outq = set(layout)
    for op in ops:
        if op[0] == 'u':
            _, q, M = op; cur[q] = M @ cur[q]
        else:
            _, c, t = op
            for q in (c, t):
                U = cur[q]
                if not started[q]: prep_from_zero(qc, U, q); started[q] = True
                else: emit_u(qc, U, q)
                cur[q] = np.eye(2, dtype=complex)
            qc.cz(c, t)
    for q in sorted(touched):
        U = cur[q]
        if not started[q]:
            prep_from_zero(qc, U, q)
        elif q in outq: emit_u(qc, U, q)
        else: to_zero(qc, U, q)
    return qc
