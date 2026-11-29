import sys; import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from hard_common import o3_best
def build():
    r = o3_best("H2", seeds=1); o = r["output_qubits"]; o[0], o[2] = o[2], o[0]; return r   # wrong output mapping
