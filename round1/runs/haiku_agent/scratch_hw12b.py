import math
import random

from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

from scratch_hw11_lib import adj, target, esp_of, grow_tree, W

random.seed(1)
GAMMA, BETA = 0.6, 0.3
RING = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]


def qaoa_ring():
    qc = QuantumCircuit(6)
    qc.h(range(6))
    for i, j in RING:
        qc.rzz(2 * GAMMA, i, j)
    for i in range(6):
        qc.rx(2 * BETA, i)
    return qc


backend = FakeTorino()
sets = []
for s in adj:
    t = grow_tree(s, n=6)
    if t:
        nodes = [s]
        seen = {s}
        for u, v in t:
            if v not in seen:
                seen.add(v)
                nodes.append(v)
        sets.append(nodes)
# dedupe node sets
uniq = {}
for nodes in sets:
    uniq.setdefault(frozenset(nodes), nodes)
print("candidate sets", len(uniq))

results = []
for key, nodes in list(uniq.items()):
    perms = [list(nodes)]
    for _ in range(12):
        p = list(nodes)
        random.shuffle(p)
        perms.append(p)
    for layout in perms:
        for sd in (11, 23, 37):
         for lvl in (3,):
            try:
                t = transpile(qaoa_ring(), basis_gates=["cz", "rz", "sx", "x"],
                              coupling_map=backend.coupling_map, initial_layout=layout,
                              optimization_level=lvl, seed_transpiler=sd)
            except Exception as ex:
                continue
            results.append((esp_of(t, target), layout, (lvl, sd), dict(t.count_ops())))

results.sort(key=lambda x: -x[0])
for r in results[:6]:
    print(round(r[0], 5), r[1], r[2], r[3])
