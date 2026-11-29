import math, numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino

_T = None
def target():
    global _T
    if _T is None:
        _T = FakeTorino().target
    return _T

def cz_err(a, b):
    t = target()
    best = None
    for k in [(a, b), (b, a)]:
        p = t["cz"].get(k) if "cz" in t else None
        if p is not None and p.error is not None:
            best = p.error if best is None else min(best, p.error)
    return best

def edges_undirected():
    t = target()
    s = set()
    for (a, b) in t["cz"].keys():
        s.add((min(a, b), max(a, b)))
    return sorted(s)

def sx_err(q):
    return target()["sx"][(q,)].error

def ro_err(q):
    return target()["measure"][(q,)].error

def esp(circ, outputs):
    t = target()
    p = 1.0
    for inst in circ.data:
        name = inst.operation.name
        qs = tuple(circ.find_bit(q).index for q in inst.qubits)
        if name in ("rz", "barrier"):
            continue
        if name == "delay":
            continue
        if name == "id":
            # id error is listed for each qubit
            pass
        props = t[name].get(qs) if name in t else None
        if props is None:
            raise ValueError(f"gate {name} on {qs} not in target")
        if props.error is not None:
            p *= (1 - props.error)
    for q in outputs:
        p *= (1 - ro_err(q))
    return p

def isa_check(circ, outputs):
    t = target()
    names = {"cz", "rz", "sx", "x", "id"}
    assert circ.num_qubits == 133
    for inst in circ.data:
        assert inst.operation.name in names, inst.operation.name
        qs = tuple(circ.find_bit(q).index for q in inst.qubits)
        if inst.operation.name == "cz":
            assert (qs in set(t["cz"].keys())), qs
        assert len(inst.operation.params) <= 1
    assert len(set(outputs)) == len(outputs)

def fidelity_check(circ, outputs, logical_psi):
    """logical_psi: statevector over len(outputs) logical qubits (little endian)."""
    used = set(outputs)
    for inst in circ.data:
        for q in inst.qubits:
            used.add(circ.find_bit(q).index)
    used = sorted(used)
    idx = {q: i for i, q in enumerate(used)}
    cc = QuantumCircuit(len(used))
    for inst in circ.data:
        qs = [idx[circ.find_bit(q).index] for q in inst.qubits]
        cc.append(inst.operation, qs)
    actual = Statevector(cc).data
    m = len(outputs)
    k = len(used)
    exp = np.zeros(2 ** k, dtype=complex)
    outpos = [idx[q] for q in outputs]
    for x in range(2 ** m):
        # build full index: logical bit i -> compact qubit outpos[i]
        full = 0
        for i in range(m):
            if (x >> i) & 1:
                full |= 1 << outpos[i]
        exp[full] = logical_psi[x]
    f = abs(np.vdot(exp, actual)) ** 2
    return f, len(used)

def h_native(qc, q):
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)
