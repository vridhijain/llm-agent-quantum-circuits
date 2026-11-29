import sys
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
from logic import *
from qiskit import transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
t_ = target()
backend = FakeTorino()
tc = transpile(w8(), backend=backend, optimization_level=3, seed_transpiler=0, basis_gates=["cz","rz","sx","x","id"])
outs = [tc.layout.final_index_layout()[i] for i in range(8)]
print("outs", outs)
for inst in tc.data:
    qs = tuple(tc.find_bit(q).index for q in inst.qubits)
    n = inst.operation.name
    if n in ("rz",): continue
    p = t_[n].get(qs)
    if p is None or p.error is None or p.error > 0.05:
        print(n, qs, None if p is None else p.error)
print("ro", [round(ro_err(q),4) for q in outs])
print("esp", esp(tc, outs))
