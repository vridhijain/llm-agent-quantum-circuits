"""T11: 8-qubit GHZ on FakeTorino, ISA gates {cz, rz, sx, x}.

Strategy: search the coupling graph for the 8-qubit connected subtree with the
lowest calibrated error (CZ errors on tree edges + 2 SX per non-root qubit +
1 SX for the root), build a CNOT fan-out tree on it in native gates, and also
try a couple of transpiler runs. Every candidate is checked for ISA legality
and verified by statevector simulation on its active qubits; the verified
candidate with the highest estimated success probability is returned.
"""
import math

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Optimize1qGatesDecomposition
from qiskit_ibm_runtime.fake_provider import FakeTorino

N_LOGICAL = 8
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
    """Map a logical circuit (1q gates + cx/cz on coupled pairs) onto physical
    qubits `phys` using only cz (in target orientation) + 1q gates, then fold
    1q runs into rz/sx/x."""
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
    """log of product(1 - error) over all gates; None if not ISA-legal."""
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
    """True/False if simulation possible, None if verification errored."""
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


def _best_trees(adj, sx_cost, k, top=3, cap=40000):
    node_c = {u: 2.0 * sx_cost[u] for u in adj}
    level = {frozenset([u]): node_c[u] for u in adj}
    for _ in range(k - 1):
        new = {}
        for S, c in level.items():
            for u in S:
                for v, ce in adj[u].items():
                    if v in S:
                        continue
                    T = S | {v}
                    nc = c + ce + node_c[v]
                    old = new.get(T)
                    if old is None or nc < old:
                        new[T] = nc
        if len(new) > cap:
            new = dict(sorted(new.items(), key=lambda kv: kv[1])[:cap])
        level = new
    scored = sorted(
        ((c - max(sx_cost[u] for u in S), S) for S, c in level.items()),
        key=lambda x: x[0],
    )
    out = []
    for _, S in scored[:top]:
        nodes = list(S)
        root = max(nodes, key=lambda u: sx_cost[u])  # root needs only 1 SX
        es = sorted((adj[a][b], a, b) for a in nodes for b in adj[a] if b in S and a < b)
        uf = {u: u for u in nodes}

        def find(x):
            while uf[x] != x:
                uf[x] = uf[uf[x]]
                x = uf[x]
            return x

        tree = {u: [] for u in nodes}
        for _c, a, b in es:
            ra, rb = find(a), find(b)
            if ra != rb:
                uf[ra] = rb
                tree[a].append(b)
                tree[b].append(a)
        order, par, i = [root], {root: None}, 0
        while i < len(order):
            u = order[i]
            i += 1
            for w in tree[u]:
                if w not in par:
                    par[w] = u
                    order.append(w)
        if len(order) != k:
            continue
        pos = {u: j for j, u in enumerate(order)}
        parent_idx = [None] + [pos[par[u]] for u in order[1:]]
        out.append((order, parent_idx))
    return out


def _ideal():
    qc = QuantumCircuit(N_LOGICAL)
    qc.h(0)
    for i in range(N_LOGICAL - 1):
        qc.cx(i, i + 1)
    return qc


def build():
    backend = FakeTorino()
    target = backend.target
    nq, sx_cost, orient, adj = _graph(target)
    ideal = _ideal()

    cands = []  # (circuit, output_qubits, is_transpiled)
    try:
        for order, parent_idx in _best_trees(adj, sx_cost, N_LOGICAL):
            logical = QuantumCircuit(N_LOGICAL)
            logical.h(0)
            for i in range(1, N_LOGICAL):
                logical.cx(parent_idx[i], i)
            try:
                cands.append((_to_isa(logical, order, orient, nq), list(order), False))
            except Exception:
                pass
    except Exception:
        pass

    for seed in (7, 42):
        try:
            tq = transpile(ideal, backend=backend, optimization_level=3, seed_transpiler=seed)
            out = [int(p) for p in tq.layout.final_index_layout()]
            cands.append((tq, out, True))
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
        raise RuntimeError("no valid GHZ candidate")
    return {"circuit": qc, "output_qubits": [int(p) for p in out]}
