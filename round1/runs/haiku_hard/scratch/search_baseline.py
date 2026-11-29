import sys
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
from logic import *
from qiskit import transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
backend = FakeTorino()
which = sys.argv[1]
qc8 = qaoa8() if which == "qaoa" else w8()
psi = qaoa_psi() if which == "qaoa" else w_psi()
best = (-1, None)
for seed in range(int(sys.argv[2])):
    t = transpile(qc8, backend=backend, optimization_level=3, seed_transpiler=seed,
                  basis_gates=["cz", "rz", "sx", "x", "id"])
    outs = [t.layout.final_index_layout()[i] for i in range(8)]
    isa_check(t, outs)
    e = esp(t, outs)
    f, k = fidelity_check(t, outs, psi)
    if f > 0.999 and e > best[0]:
        best = (e, seed, f, k, t.count_ops(), outs)
print(which, "BEST", best)
