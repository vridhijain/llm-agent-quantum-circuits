import itertools
import math
import sys

import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino

backend = FakeTorino()
target = backend.target
cmap = backend.coupling_map
edges = list(cmap.get_edges())
print("n_qubits", backend.num_qubits, "n_edges", len(edges))
print("ops", list(target.operation_names))


def err(name, qargs):
    try:
        props = target[name][tuple(qargs)]
        return props.error if props is not None and props.error is not None else 0.0
    except KeyError:
        return None


cz_err = {}
for a, b in edges:
    e = err("cz", (a, b))
    if e is not None:
        cz_err[(a, b)] = e
        cz_err[(b, a)] = e
print("cz edges with error:", len(cz_err) // 2)
sx_err = {q: err("sx", (q,)) for q in range(133)}
print("sample sx", [sx_err[q] for q in range(5)])
print("sample rz", err("rz", (0,)), "x", err("x", (0,)))
print("sample cz", [ (e, cz_err[e]) for e in list(cz_err)[:4]])
