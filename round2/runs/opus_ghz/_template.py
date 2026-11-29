"""__N__-qubit GHZ on FakeTorino.

Approach: choose a connected set of __N__ physical qubits (found offline by simulated annealing
over the k-cardinality-tree problem, weights = -log(1-err) for readout, 2x sx and CZ), take the
minimum-error spanning tree of the induced subgraph (recomputed here from FakeTorino().target),
and fan out a GHZ along that tree: root gets H, each child gets H . CZ(parent,child) . H
(= CNOT parent->child). Exactly n-1 CZs and 2n-1 sx; rz is virtual (error 0). Clifford only.
"""
import math, heapq
from collections import deque
import numpy as np
from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

QUBITS = __QUBITS__


def _h(qc, q):
    qc.rz(np.pi / 2, q); qc.sx(q); qc.rz(np.pi / 2, q)


def build():
    T = FakeTorino().target
    L = lambda e: -math.log(1 - e)
    S = set(QUBITS)
    adj = {q: {} for q in S}
    for (a, b), v in T['cz'].items():
        if a in S and b in S and v.error is not None and v.error < 0.5:
            adj[a][b] = (L(v.error), (a, b)) if b not in adj[a] or L(v.error) < adj[a][b][0] else adj[a][b]
    # Prim MST
    start = min(S); seen = {start}; tree = {q: [] for q in S}
    h = [(w, start, b) for b, (w, _) in adj[start].items()]; heapq.heapify(h)
    while h:
        w, a, b = heapq.heappop(h)
        if b in seen: continue
        seen.add(b); tree[a].append(b); tree[b].append(a)
        for c, (w2, _) in adj[b].items():
            if c not in seen: heapq.heappush(h, (w2, b, c))
    assert len(seen) == len(S)
    # root = qubit with worst sx error (root needs only one sx)
    root = max(sorted(S), key=lambda q: T['sx'][(q,)].error)
    qc = QuantumCircuit(T.num_qubits)
    _h(qc, root)
    order = [root]; par = {root: None}; dq = deque([root])
    while dq:
        p = dq.popleft()
        for c in sorted(tree[p]):
            if c in par: continue
            par[c] = p; order.append(c); dq.append(c)
            _h(qc, c); qc.cz(*adj[p][c][1]); _h(qc, c)
    return {"circuit": qc, "output_qubits": order}
