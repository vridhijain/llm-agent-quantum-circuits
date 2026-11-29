import sys; import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from hard_common import o3_best
def build():
    r = o3_best("H1", seeds=1); used = set(r["output_qubits"]); free = next(q for q in range(133) if q not in used)
    r["circuit"].x(free); return r   # dirty ancilla
