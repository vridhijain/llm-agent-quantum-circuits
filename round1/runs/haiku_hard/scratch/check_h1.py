import sys, math, importlib.util
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
import numpy as np
spec = importlib.util.spec_from_file_location("h1", "/home/claude/exp/runs/haiku_hard/h1_hw_ghz16.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r = m.build()
qc, outs = r["circuit"], r["output_qubits"]
isa_check(qc, outs)
psi = np.zeros(2**16, dtype=complex); psi[0] = psi[-1] = 1/np.sqrt(2)
f, k = fidelity_check(qc, outs, psi)
print("fid", f, "touched", k, "esp", esp(qc, outs), "ngates", len(qc.data))
