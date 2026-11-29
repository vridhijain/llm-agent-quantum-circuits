from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino


def _est_success(tc, target):
    p = 1.0
    for inst in tc.data:
        name = inst.operation.name
        if name in ("barrier", "delay"):
            continue
        try:
            q = tuple(tc.find_bit(x).index for x in inst.qubits)
            props = target[name].get(q)
            e = props.error if (props is not None and props.error is not None) else 0.0
        except Exception:
            e = 0.0
        p *= (1.0 - e)
    return p


def build():
    gamma, beta = 0.6, 0.3
    edges = [(0, 1), (1, 2), (2, 3), (3, 4), (4, 5), (5, 0)]
    qc = QuantumCircuit(6)
    qc.h(range(6))
    for i, j in edges:
        qc.rzz(2 * gamma, i, j)
    for i in range(6):
        qc.rx(2 * beta, i)

    backend = FakeTorino()
    best = None
    for seed in range(6):
        tc = transpile(qc, backend=backend, optimization_level=3, seed_transpiler=seed)
        s = _est_success(tc, backend.target)
        if best is None or s > best[0]:
            best = (s, tc)
    tc = best[1]
    out = [int(p) for p in tc.layout.final_index_layout(filter_ancillas=True)]
    return {"circuit": tc, "output_qubits": out}
