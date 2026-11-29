"""H3: 8-qubit W state on FakeTorino.

Logical circuit: X on qubit 0, then for k = 0..6 a controlled-Ry(2*acos(sqrt(1/(8-k))))
from logical k to k+1 followed by CX(k+1 -> k). It is a chain, so it runs on a
physical path of 8 qubits. The path (5,6,7,8,17,27,28,29) was chosen by enumerating
all 1580 simple 8-qubit paths on the heavy-hex graph, ranking them by CZ, sx and
readout error, and evaluating the top candidates' exact ESP after transpiling.
Transpilation at optimization_level=3 on a line coupling map (no routing) resynthesizes
each 2-qubit block with 2 CZ. Total: 14 CZ.
"""
import math
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap

PATH = [5, 6, 7, 8, 17, 27, 28, 29]


def _logical():
    n = 8
    qc = QuantumCircuit(n)
    qc.x(0)
    for k in range(n - 1):
        th = 2 * math.acos(math.sqrt(1 / (n - k)))
        qc.cry(th, k, k + 1)
        qc.cx(k + 1, k)
    return qc


def build():
    line = CouplingMap([[i, i + 1] for i in range(7)] + [[i + 1, i] for i in range(7)])
    tc = transpile(
        _logical(),
        coupling_map=line,
        basis_gates=["cz", "rz", "sx", "x", "id"],
        optimization_level=3,
        initial_layout=list(range(8)),
        seed_transpiler=0,
    )
    qc = QuantumCircuit(133)
    for inst in tc.data:
        qs = [PATH[tc.find_bit(q).index] for q in inst.qubits]
        qc.append(inst.operation, qs)
    return {"circuit": qc, "output_qubits": list(PATH)}
