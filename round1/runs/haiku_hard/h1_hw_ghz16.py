"""H1: 16-qubit GHZ state on FakeTorino.

Physical qubit set was chosen by simulated annealing over connected 16-qubit
subsets of the heavy-hex coupling graph, scored by (minimum spanning tree of CZ
errors) + (single-qubit sx cost of the H gates) + (readout error). The CZ tree
is the minimum-error spanning tree of the induced subgraph; the root is the
qubit with the worst sx error (it needs one H instead of two).
"""
import math
from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

SUBSET = [5, 6, 7, 8, 17, 18, 27, 28, 29, 30, 31, 32, 33, 37, 51, 52]


def _h(qc, q):
    # H = e^{i pi/4} RZ(pi/2) SX RZ(pi/2)
    qc.rz(math.pi / 2, q)
    qc.sx(q)
    qc.rz(math.pi / 2, q)


def build():
    target = FakeTorino().target
    nodes = set(SUBSET)

    def cz_e(a, b):
        best = None
        for k in ((a, b), (b, a)):
            p = target["cz"].get(k) if "cz" in target else None
            if p is not None and p.error is not None:
                if best is None or p.error < best[0]:
                    best = (p.error, k)
        return best

    # candidate edges inside the subset
    cand = []
    for a in SUBSET:
        for b in SUBSET:
            if a < b:
                r = cz_e(a, b)
                if r is not None and r[0] < 1.0:
                    cand.append((r[0], a, b, r[1]))
    cand.sort()
    parent = {q: q for q in SUBSET}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    tree = []
    for err, a, b, k in cand:
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb
            tree.append((k, a, b))
    assert len(tree) == 15

    # root = worst sx qubit
    def sx_err(q):
        return target["sx"][(q,)].error

    root = max(SUBSET, key=sx_err)
    adj = {q: [] for q in SUBSET}
    for _, a, b in tree:
        adj[a].append(b)
        adj[b].append(a)
    order = [root]
    seen = {root}
    edges = []  # (control, target) in BFS order
    i = 0
    while i < len(order):
        u = order[i]
        i += 1
        for v in adj[u]:
            if v not in seen:
                seen.add(v)
                order.append(v)
                edges.append((u, v))

    qc = QuantumCircuit(133)
    _h(qc, root)
    for p, c in edges:
        # CNOT(p, c) = H_c CZ(p, c) H_c
        _h(qc, c)
        qc.cz(p, c)
        _h(qc, c)
    outputs = [root] + [c for _, c in edges]
    return {"circuit": qc, "output_qubits": outputs}
