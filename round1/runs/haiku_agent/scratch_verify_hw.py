import importlib.util
import math
import os

import numpy as np
from functools import reduce
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino
from scipy.linalg import expm

D = "/home/claude/exp/runs/haiku_agent"
backend = FakeTorino()
edges = set(tuple(e) for e in backend.coupling_map.get_edges())
target = backend.target


def load(fname):
    spec = importlib.util.spec_from_file_location(fname[:-3], os.path.join(D, fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build()


def esp(qc):
    p = 1.0
    for inst in qc.data:
        name = inst.operation.name
        if name in ("barrier", "delay", "rz"):
            continue
        qargs = tuple(qc.find_bit(q).index for q in inst.qubits)
        try:
            pr = target[name][qargs]
            e = pr.error if pr is not None and pr.error is not None else 0.0
        except KeyError:
            e = 0.0
        p *= 1 - e
    return p


def check_isa(qc):
    names = set()
    ok = True
    for inst in qc.data:
        n = inst.operation.name
        names.add(n)
        if n in ("barrier", "delay", "id"):
            continue
        if n not in ("cz", "rz", "sx", "x"):
            ok = False
        if n == "cz":
            a, b = (qc.find_bit(q).index for q in inst.qubits)
            if (a, b) not in edges:
                ok = False
    return ok, names


def reduced_state(qc, outs):
    active = sorted({qc.find_bit(q).index for inst in qc.data for q in inst.qubits} | set(outs))
    m = {p: i for i, p in enumerate(active)}
    red = QuantumCircuit(len(active))
    for inst in qc.data:
        red.append(inst.operation, [m[qc.find_bit(q).index] for q in inst.qubits])
    sv = Statevector(red).data
    return active, m, sv


def logical_amplitudes(active, m, sv, outs):
    n = len(outs)
    amp = np.zeros(2 ** n, complex)
    for x in range(2 ** n):
        idx = 0
        for i, p in enumerate(outs):
            if (x >> i) & 1:
                idx |= 1 << m[p]
        amp[x] = sv[idx]
    # weight outside the output-qubit-only subspace (others must be |0>)
    total = np.sum(np.abs(sv) ** 2)
    inside = np.sum(np.abs(amp) ** 2)
    return amp, inside, total


# T11
res = load("t11_hw_ghz8.py")
qc, outs = res["circuit"], res["output_qubits"]
ok_isa, names = check_isa(qc)
print("T11 qubits", qc.num_qubits, "outs", outs, "isa", ok_isa, "gates", sorted(names))
active, m, sv = reduced_state(qc, outs)
amp, inside, total = logical_amplitudes(active, m, sv, outs)
ghz = np.zeros(2 ** 8, complex)
ghz[0] = ghz[-1] = 1 / math.sqrt(2)
fid = abs(np.vdot(ghz, amp)) ** 2
print("T11 fidelity", round(fid, 6), "subspace weight", round(inside, 6), "total", round(total, 6))
print("T11 ESP", round(esp(qc), 5), "ops", dict(qc.count_ops()))

# T12
res = load("t12_hw_qaoa6.py")
qc, outs = res["circuit"], res["output_qubits"]
ok_isa, names = check_isa(qc)
print("T12 qubits", qc.num_qubits, "outs", outs, "isa", ok_isa, "gates", sorted(names))
active, m, sv = reduced_state(qc, outs)
amp, inside, total = logical_amplitudes(active, m, sv, outs)
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]])
Z = np.array([[1, 0], [0, -1]])


def op_on(n, pm):
    ops = [I2] * n
    for q, P in pm.items():
        ops[q] = P
    return reduce(np.kron, list(reversed(ops)))


n = 6
RING = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
HC = sum(op_on(n, {i: Z, j: Z}) for i, j in RING)
HB = sum(op_on(n, {i: X}) for i in range(n))
plus = np.ones(2 ** n) / 2 ** (n / 2)
psi = expm(-1j * 0.3 * HB) @ expm(-1j * 0.6 * HC) @ plus
fid = abs(np.vdot(psi, amp)) ** 2
print("T12 fidelity", round(fid, 6), "subspace weight", round(inside, 6), "total", round(total, 6))
print("T12 ESP", round(esp(qc), 5), "ops", dict(qc.count_ops()))
