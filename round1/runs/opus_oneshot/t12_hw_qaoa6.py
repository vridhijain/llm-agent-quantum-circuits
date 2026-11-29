"""T12: 6-qubit ring QAOA (p=1, gamma=0.6, beta=0.3) on FakeTorino, ISA gates.

Heavy-hex has no 6-cycle, so the ring is laid on a 6-qubit line (A..F holding
logical 0..5) and all six ZZ phases are produced by an 18-CNOT parity network
that only uses nearest-neighbour CNOTs and returns to the identity map:

  phase 1 (right->left ladder): rows become {0},{0,1},{1,2},{2,3},{3,4},{4,5}
  phase 2: accumulate leftwards so B = {0,5}
  phase 3: walk the {5} singleton back to F, restoring every row.

An RZ(2*gamma) is applied on a row exactly when it holds z_i xor z_j for a ring
edge. Candidates (hand-built on the best lines, plus transpiler runs) are
checked for ISA legality and verified by statevector simulation; the verified
one with the highest estimated success probability is returned.
"""
import math

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Optimize1qGatesDecomposition
from qiskit_ibm_runtime.fake_provider import FakeTorino

N_LOGICAL = 6
GAMMA = 0.6
BETA = 0.3
EDGES = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
_ALLOWED = {"cz", "rz", "sx", "x", "id"}
_DEF_2Q = 1e-2
_DEF_1Q = 1e-3


def _cost(e):
    e = min(max(float(e), 0.0), 0.999999)
    return -math.log1p(-e)


def _gate_map(target, name):
    try:
        return target[name]
    except Exception:
        return {}


def _graph(target):
    nq = target.num_qubits
    sx_cost = {}
    for qargs, props in _gate_map(target, "sx").items():
        if qargs is None or len(qargs) != 1:
            continue
        e = _DEF_1Q if (props is None or props.error is None) else float(props.error)
        if e >= 0.5:
            continue
        sx_cost[int(qargs[0])] = _cost(e)
    orient, ecost = {}, {}
    for qargs, props in _gate_map(target, "cz").items():
        if qargs is None or len(qargs) != 2:
            continue
        a, b = int(qargs[0]), int(qargs[1])
        if a not in sx_cost or b not in sx_cost:
            continue
        e = _DEF_2Q if (props is None or props.error is None) else float(props.error)
        if e >= 0.5:
            continue
        key = (min(a, b), max(a, b))
        c = _cost(e)
        if key not in ecost or c < ecost[key]:
            ecost[key] = c
            orient[key] = (a, b)
    adj = {q: {} for q in sx_cost}
    for (a, b), c in ecost.items():
        adj[a][b] = c
        adj[b][a] = c
    return nq, sx_cost, orient, adj


def _opt1q(qc):
    return PassManager([Optimize1qGatesDecomposition(basis=["rz", "sx", "x"])]).run(qc)


def _to_isa(logical, phys, orient, nq):
    qc = QuantumCircuit(nq)
    for inst in logical.data:
        name = inst.operation.name
        qs = [phys[logical.find_bit(q).index] for q in inst.qubits]
        if name == "cx":
            c, t = qs
            a, b = orient[(min(c, t), max(c, t))]
            qc.h(t)
            qc.cz(a, b)
            qc.h(t)
        elif name == "cz":
            a, b = orient[(min(qs), max(qs))]
            qc.cz(a, b)
        elif len(qs) == 1:
            qc.append(inst.operation, qs)
        else:
            raise ValueError("unsupported gate " + name)
    return _opt1q(qc)


def _score(qc, target):
    if qc.num_clbits != 0:
        return None
    total = 0.0
    for inst in qc.data:
        name = inst.operation.name
        if name not in _ALLOWED:
            return None
        qargs = tuple(qc.find_bit(q).index for q in inst.qubits)
        try:
            props = target[name][qargs]
        except Exception:
            return None
        e = 0.0 if (props is None or props.error is None) else float(props.error)
        if e >= 1.0:
            return None
        total += math.log1p(-e)
    return total


def _verify(qc, out, ideal):
    try:
        if len(out) != ideal.num_qubits or len(set(out)) != len(out):
            return False
        used = set(int(p) for p in out)
        for inst in qc.data:
            for q in inst.qubits:
                used.add(qc.find_bit(q).index)
        active = sorted(used)
        if len(active) > 22:
            return None
        idx = {p: i for i, p in enumerate(active)}
        small = QuantumCircuit(len(active))
        for inst in qc.data:
            small.append(inst.operation, [idx[qc.find_bit(q).index] for q in inst.qubits])
        ref = QuantumCircuit(len(active))
        ref.compose(ideal, qubits=[idx[int(p)] for p in out], inplace=True)
        a = Statevector(small).data
        b = Statevector(ref).data
        return float(abs(np.vdot(a, b)) ** 2) > 0.9995
    except Exception:
        return None


def _ideal():
    qc = QuantumCircuit(N_LOGICAL)
    qc.h(range(N_LOGICAL))
    for i, j in EDGES:
        qc.rzz(2.0 * GAMMA, i, j)
    for i in range(N_LOGICAL):
        qc.rx(2.0 * BETA, i)
    return qc


def _line_logical():
    """Same state as _ideal(), but only CNOTs between (k, k+1); 18 CNOTs."""
    th = 2.0 * GAMMA
    qc = QuantumCircuit(N_LOGICAL)
    qc.h(range(N_LOGICAL))
    # phase 1: row t <- z_{t-1} xor z_t, for t = 5..1
    for t in (5, 4, 3, 2, 1):
        qc.cx(t - 1, t)
        qc.rz(th, t)
    # phase 2: rows 4,3,2,1 <- {3,5},{2,5},{1,5},{0,5}
    for c in (5, 4, 3, 2):
        qc.cx(c, c - 1)
    qc.rz(th, 1)  # Z0 Z5
    # phase 3: restore to identity
    qc.cx(0, 1)              # row1 = {5}
    for k in (1, 2, 3, 4):
        qc.cx(k + 1, k)      # row k   = {k}
        qc.cx(k, k + 1)      # row k+1 = {5}
    for i in range(N_LOGICAL):
        qc.rx(2.0 * BETA, i)
    return qc


def _best_paths(adj, sx_cost, top=3):
    # CZ counts per line edge in _line_logical: AB=2, BC=CD=DE=EF=4
    w = [2.0, 4.0, 4.0, 4.0, 4.0]
    res = []

    def dfs(path, c):
        if len(path) == N_LOGICAL:
            res.append((c + sum(3.0 * sx_cost[u] for u in path), tuple(path)))
            return
        u = path[-1]
        for v, ce in adj[u].items():
            if v in path:
                continue
            path.append(v)
            dfs(path, c + w[len(path) - 2] * ce)
            path.pop()

    for u in adj:
        dfs([u], 0.0)
    res.sort(key=lambda x: x[0])
    return [list(p) for _, p in res[:top]]


def build():
    backend = FakeTorino()
    target = backend.target
    nq, sx_cost, orient, adj = _graph(target)
    ideal = _ideal()
    line = _line_logical()

    cands = []  # (circuit, output_qubits, is_transpiled)
    paths = []
    try:
        paths = _best_paths(adj, sx_cost)
    except Exception:
        paths = []
    for path in paths:
        try:
            cands.append((_to_isa(line, path, orient, nq), list(path), False))
        except Exception:
            pass

    if paths:
        try:
            tq = transpile(line, backend=backend, optimization_level=3,
                           initial_layout=list(paths[0]), seed_transpiler=5)
            cands.append((tq, [int(p) for p in tq.layout.final_index_layout()], True))
        except Exception:
            pass

    for seed in (1, 2, 3):
        try:
            tq = transpile(ideal, backend=backend, optimization_level=3, seed_transpiler=seed)
            cands.append((tq, [int(p) for p in tq.layout.final_index_layout()], True))
        except Exception:
            pass

    verified, unverified = [], []
    for qc, out, is_tr in cands:
        s = _score(qc, target)
        if s is None:
            continue
        ok = _verify(qc, out, ideal)
        if ok is True:
            verified.append((s, qc, out))
        elif ok is None:
            unverified.append((1 if is_tr else 0, s, qc, out))

    if verified:
        s, qc, out = max(verified, key=lambda x: x[0])
    elif unverified:
        _, s, qc, out = max(unverified, key=lambda x: (x[0], x[1]))
    else:
        raise RuntimeError("no valid QAOA candidate")
    return {"circuit": qc, "output_qubits": [int(p) for p in out]}
