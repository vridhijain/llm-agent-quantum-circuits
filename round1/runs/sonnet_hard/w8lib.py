import numpy as np, math
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
def w_circuit(steps, n=8):
    """steps: list of (p, c, kind) kind 'spine' or 'leaf'; logical idx 0..n-1 positions; first step pool starts at p of steps[0]."""
    qc=QuantumCircuit(n)
    m=n
    first=True
    for p,c,kind in steps:
        if kind=='spine': th=math.acos(math.sqrt(1/m))   # cos^2 = 1/m stays final at p
        else: th=math.asin(math.sqrt(1/m))              # final at c
        # want |10> -> cos(a)|10> + sin(a)|01> where for spine: a=th ; leaf: a = pi/2 - th... define by amplitude of |01>
        a = math.asin(math.sqrt(1-1/m)) if kind=='spine' else math.asin(math.sqrt(1/m))
        # |01> amplitude sin(a)
        if first:
            qc.x(p); qc.ry(2*a,c); qc.h(p); qc.cz(c,p); qc.h(p)
            first=False
        else:
            qc.ry(a,c); qc.cz(p,c); qc.ry(-a,c)   # |10> -> |1>(cos 2a'...) tuned below
            qc.h(p); qc.cz(c,p); qc.h(p)
        m-=1
    return qc
