import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
import grade_scale as g, qcheck as Q
from qiskit import transpile
def build():
    t = transpile(g.logical("qaoa20"), Q.backend(), optimization_level=3, seed_transpiler=0)
    return {"circuit": t, "output_qubits": list(t.layout.final_index_layout())}
