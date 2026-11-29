import sys; import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
from hard_common import pack
def build():
    qc = QuantumCircuit(8); qc.x(0)
    for k in range(7): qc.cry(np.arccos(np.sqrt(1/(8-k))), k, k+1); qc.cx(k+1, k)   # half-angle error
    return pack(transpile(qc, FakeTorino(), optimization_level=3, seed_transpiler=0))
