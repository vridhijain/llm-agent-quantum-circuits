"""H2: 8-qubit QAOA p=1 (cube graph, gamma=0.5, beta=0.25) on FakeTorino.

The logical circuit (H layer, 12 RZZ(2*gamma) gates, RX(2*beta) layer) is transpiled
with the FakeTorino backend at optimization_level=3. The heavy-hex graph has no 4-cycles,
so the cube needs routing. The initial layout came from a hill-climbing search over
8-qubit placements (random restarts, swap/move mutations) that maximized the exact ESP
of the transpiled circuit. build() tries a few top layouts and transpiler seeds and
returns the circuit with the highest ESP.
"""
import math
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

EDGES = [(0, 1), (1, 2), (2, 3), (3, 0), (4, 5), (5, 6), (6, 7), (7, 4), (0, 4), (1, 5), (2, 6), (3, 7)]
GAMMA = 0.5
BETA = 0.25
LAYOUTS = [
    [102, 103, 111, 101, 98, 99, 100, 92],
    [80, 92, 99, 100, 98, 101, 111, 82],
    [81, 73, 100, 99, 80, 92, 98, 82],
]


def _logical():
    qc = QuantumCircuit(8)
    qc.h(range(8))
    for i, j in EDGES:
        qc.rzz(2 * GAMMA, i, j)
    for i in range(8):
        qc.rx(2 * BETA, i)
    return qc


def _esp(qc, outputs, target):
    p = 1.0
    for inst in qc.data:
        name = inst.operation.name
        if name == "rz":
            continue
        qs = tuple(qc.find_bit(q).index for q in inst.qubits)
        props = target[name].get(qs)
        if props is not None and props.error is not None:
            p *= 1 - props.error
    for q in outputs:
        p *= 1 - target["measure"][(q,)].error
    return p


def build():
    backend = FakeTorino()
    target = backend.target
    best = None
    for layout in LAYOUTS:
        for seed in range(8):
            t = transpile(
                _logical(),
                backend=backend,
                optimization_level=3,
                seed_transpiler=seed,
                initial_layout=layout,
                basis_gates=["cz", "rz", "sx", "x", "id"],
            )
            outs = [t.layout.final_index_layout()[i] for i in range(8)]
            e = _esp(t, outs, target)
            if best is None or e > best[0]:
                best = (e, t, outs)
    _, qc, outs = best
    # Expand to the full 133-qubit register (transpiled output is already 133 wide).
    return {"circuit": qc, "output_qubits": outs}
