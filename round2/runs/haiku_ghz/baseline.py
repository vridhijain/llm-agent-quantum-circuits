import sys
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
from esp_lib import esp
backend = FakeTorino(); t = backend.target
for n in (64, 100):
    vals = []
    for seed in range(20):
        qc = QuantumCircuit(n); qc.h(0)
        for i in range(n-1): qc.cx(i, i+1)
        tc = transpile(qc, backend, optimization_level=3, seed_transpiler=seed)
        vals.append(esp(tc, t, tc.layout.final_index_layout()))
    nz = [v for v in vals if v > 0]
    print(n, "O3 best ESP", max(vals), "seeds with ESP>0:", len(nz), "of 20", "median nonzero", sorted(nz)[len(nz)//2] if nz else None); sys.stdout.flush()
