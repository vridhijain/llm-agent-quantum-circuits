from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino


def _best_path(target, length):
    err = {}
    adj = {}
    for key, props in target["cz"].items():
        if key is None or len(key) != 2:
            continue
        a, b = key
        e = props.error if (props is not None and props.error is not None) else 0.0
        k = (min(a, b), max(a, b))
        err[k] = min(err.get(k, 1.0), e)
        adj.setdefault(a, set()).add(b)
        adj.setdefault(b, set()).add(a)

    best = [None, 1e9]

    def dfs(path, cost):
        if cost >= best[1]:
            return
        if len(path) == length:
            best[0], best[1] = list(path), cost
            return
        last = path[-1]
        for nb in adj.get(last, ()):
            if nb in path:
                continue
            path.append(nb)
            dfs(path, cost + err[(min(last, nb), max(last, nb))])
            path.pop()

    for s in sorted(adj):
        dfs([s], 0.0)
    return best[0]


def build():
    backend = FakeTorino()
    path = _best_path(backend.target, 8)
    qc = QuantumCircuit(8)
    qc.h(0)
    for i in range(7):
        qc.cx(i, i + 1)
    tc = transpile(qc, backend=backend, initial_layout=path,
                   optimization_level=3, seed_transpiler=11)
    try:
        out = [int(p) for p in tc.layout.final_index_layout(filter_ancillas=True)]
    except Exception:
        out = list(path)
    return {"circuit": tc, "output_qubits": out}
