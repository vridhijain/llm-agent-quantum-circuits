import sys; import os; sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")))
from hard_common import o3_best
def build(): return o3_best("H3")
