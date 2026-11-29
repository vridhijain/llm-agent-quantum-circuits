import sys, importlib.util
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
from logic import w_psi
spec = importlib.util.spec_from_file_location("h3", "/home/claude/exp/runs/haiku_hard/h3_hw_w8.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r = m.build(); qc, outs = r["circuit"], r["output_qubits"]
isa_check(qc, outs)
print("fid", fidelity_check(qc, outs, w_psi())[0], "esp", esp(qc, outs), qc.count_ops())
