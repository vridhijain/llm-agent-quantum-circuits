"""100-qubit GHZ on FakeTorino.

Approach: choose a connected set of 100 physical qubits (found offline by simulated annealing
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

QUBITS = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 18, 22, 23, 24, 26, 27, 28, 29, 30, 31, 32, 33, 35, 36, 37, 43, 44, 45, 46, 47, 48, 49, 51, 52, 54, 55, 56, 60, 61, 62, 63, 64, 65, 66, 67, 68, 69, 70, 71, 72, 73, 75, 76, 77, 78, 79, 80, 81, 82, 83, 84, 85, 87, 88, 89, 91, 92, 93, 94, 95, 96, 98, 99, 100, 101, 102, 103, 104, 106, 107, 108, 109, 111, 112, 113, 119, 120, 121, 122, 123, 124, 125, 126, 127, 128, 131, 132]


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
