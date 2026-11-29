import math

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


def grow_tree(start, n):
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


def esp_of(circ, tgt):
    p = 1.0
    for inst in circ.data:
        name = inst.operation.name
        if name in ("barrier", "delay", "rz"):
            continue
        qargs = tuple(circ.find_bit(q).index for q in inst.qubits)
        try:
            props = tgt[name][qargs]
            e = props.error if props is not None and props.error is not None else 0.0
        except KeyError:
            e = 0.0
        p *= (1 - e)
    return p
