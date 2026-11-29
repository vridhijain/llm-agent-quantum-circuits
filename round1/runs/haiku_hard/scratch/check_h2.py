import sys, importlib.util, time
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
from logic import qaoa_psi
spec = importlib.util.spec_from_file_location("h2", "/home/claude/exp/runs/haiku_hard/h2_hw_qaoa_cube.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
t0 = time.time(); r = m.build(); print("build s", round(time.time()-t0,1))
qc, outs = r["circuit"], r["output_qubits"]
print(qc.num_qubits, outs)
isa_check(qc, outs)
print("fid", fidelity_check(qc, outs, qaoa_psi())[0], "esp", esp(qc, outs), qc.count_ops())
