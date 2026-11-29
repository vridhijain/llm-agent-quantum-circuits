import heapq
import math

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino

backend = FakeTorino()
target = backend.target
edges = [tuple(e) for e in backend.coupling_map.get_edges()]
adj = {}
for a, b in edges:
    adj.setdefault(a, set()).add(b)
    adj.setdefault(b, set()).add(a)


def cz_err(a, b):
    try:
        p = target["cz"][(a, b)]
        return p.error if p is not None and p.error is not None else 0.0
    except KeyError:
        return None


W = {}
for a, b in edges:
    e = cz_err(a, b)
    if e is not None and e < 1:
        W[frozenset((a, b))] = -math.log(1 - e)


def tree_cost(tree_edges):
    return sum(W[frozenset(e)] for e in tree_edges)


# grow 8-node trees greedily (Prim-like) from every start node, keep the best
def grow(start, n=8):
    nodes = {start}
    tedges = []
    while len(nodes) < n:
        best = None
        for u in nodes:
            for v in adj[u]:
                if v in nodes:
                    continue
                c = W.get(frozenset((u, v)))
                if c is None:
                    continue
                if best is None or c < best[0]:
                    best = (c, u, v)
        if best is None:
            return None
        _, u, v = best
        nodes.add(v)
        tedges.append((u, v))
    return tedges


cands = []
for s in adj:
    t = grow(s)
    if t:
        cands.append((tree_cost(t), s, t))
cands.sort(key=lambda x: x[0])
print("greedy best costs", [round(c[0], 4) for c in cands[:5]])


def ghz_circuit(tree, nodes_order):
    # logical qubits index = position in nodes_order
    idx = {p: i for i, p in enumerate(nodes_order)}
    qc = QuantumCircuit(len(nodes_order))
    qc.h(0)
    # BFS order from root (logical 0 = first node)
    root = nodes_order[0]
    children = {}
    for u, v in tree:
        children.setdefault(u, []).append(v)
        children.setdefault(v, []).append(u)
    seen = {root}
    frontier = [root]
    while frontier:
        nxt = []
        for u in frontier:
            for v in children.get(u, []):
                if v not in seen:
                    seen.add(v)
                    qc.cx(idx[u], idx[v])
                    nxt.append(v)
        frontier = nxt
    return qc


def esp(circ):
    p = 1.0
    for inst in circ.data:
        name = inst.operation.name
        if name in ("barrier", "delay"):
            continue
        qargs = tuple(circ.find_bit(q).index for q in inst.qubits)
        if name == "rz":
            continue
        try:
            props = target[name][qargs]
            e = props.error if props is not None and props.error is not None else 0.0
        except KeyError:
            e = 0.0
        p *= (1 - e)
    return p


def reduced_fidelity(circ, nlog):
    active = sorted({circ.find_bit(q).index for inst in circ.data for q in inst.qubits})
    m = {p: i for i, p in enumerate(active)}
    red = QuantumCircuit(len(active))
    for inst in circ.data:
        red.append(inst.operation, [m[circ.find_bit(q).index] for q in inst.qubits])
    sv = Statevector(red).data
    # GHZ on the final output qubits: we check only fidelity with GHZ over active qubits
    return active, sv


results = []
for cost, s, tree in cands[:60]:
    nodes = [s]
    seen = {s}
    for u, v in tree:
        if v not in seen:
            seen.add(v)
            nodes.append(v)
    for u, v in tree:
        pass
    qc = ghz_circuit(tree, nodes)
    layout = nodes
    t = transpile(qc, backend=None, basis_gates=["cz", "rz", "sx", "x"], coupling_map=backend.coupling_map,
                  initial_layout=layout, optimization_level=3, seed_transpiler=7)
    p = esp(t)
    results.append((p, cost, nodes, t))

results.sort(key=lambda x: -x[0])
for p, cost, nodes, t in results[:8]:
    print(round(p, 5), round(cost, 4), nodes, "ops", dict(t.count_ops()))
