# Writes reference (must PASS) and mutant (must FAIL) submissions into validation/{ref,mut_*}/
import os, textwrap
V = os.path.join(os.path.dirname(os.path.abspath(__file__)), "validation")
HDR = "import numpy as np\nfrom qiskit import QuantumCircuit, transpile\n"
W = lambda n, ang: f"""
def build():
    n={n}; qc=QuantumCircuit(n); qc.x(0)
    for k in range(n-1):
        th={ang}
        qc.cry(th,k,k+1); qc.cx(k+1,k)
    return qc
"""
GHZLINE = """
def build():
    qc=QuantumCircuit(12); qc.h(5); qc.cx(5,6)
    for s in range(1,6):
        qc.cx(5-s+1,5-s); 
        if 6+s<12: qc.cx(6+s-1,6+s)
    return qc
"""
QFTHAND = lambda n, sign, swaps: f"""
def build():
    n={n}; qc=QuantumCircuit(n)
    for j in reversed(range(n)):
        qc.h(j)
        for k in reversed(range(j)):
            qc.cp({sign}np.pi/2**(j-k), k, j)
    {'for i in range(n//2): qc.swap(i,n-1-i)' if swaps else 'pass'}
    return qc
"""
GROV = lambda n, marked, k: f"""
def oracle(qc,n,m):
    for i in range(n):
        if not (m>>i)&1: qc.x(i)
    qc.h(n-1); qc.mcx(list(range(n-1)),n-1); qc.h(n-1)
    for i in range(n):
        if not (m>>i)&1: qc.x(i)
def diffuser(qc,n):
    qc.h(range(n)); qc.x(range(n)); qc.h(n-1); qc.mcx(list(range(n-1)),n-1); qc.h(n-1); qc.x(range(n)); qc.h(range(n))
def build():
    n={n}; qc=QuantumCircuit(n); qc.h(range(n))
    for _ in range({k}):
        for m in {marked}: oracle(qc,n,m)
        diffuser(qc,n)
    return qc
"""
QAOA = lambda gf, bf: f"""
def build():
    g,b=0.4,0.7; qc=QuantumCircuit(4); qc.h(range(4))
    for i,j in [(0,1),(1,2),(2,3),(3,0),(0,2)]: qc.rzz({gf},i,j)
    qc.rx({bf},range(4)); return qc
"""
HWT = lambda logical, do_transpile: f"""
from qiskit_ibm_runtime.fake_provider import FakeTorino
def build():
    {logical}
    if {do_transpile}:
        t=transpile(qc, FakeTorino(), optimization_level=3, seed_transpiler=0)
        return {{"circuit": t, "output_qubits": t.layout.final_index_layout()}}
    from qiskit import QuantumCircuit as Q
    big=Q(133); big.compose(qc, range(qc.num_qubits), inplace=True)
    return {{"circuit": big, "output_qubits": list(range(qc.num_qubits))}}
"""
G8 = "qc=QuantumCircuit(8); qc.h(0); [qc.cx(i,i+1) for i in range(7)]"
Q6 = "qc=QuantumCircuit(6); qc.h(range(6)); [qc.rzz(1.2,i,(i+1)%6) for i in range(6)]; qc.rx(0.6,range(6))"
REF = {
 "t01_ghz5": "def build():\n    qc=QuantumCircuit(5); qc.h(0)\n    for i in range(4): qc.cx(i,i+1)\n    return qc\n",
 "t02_ghz12_line": GHZLINE,
 "t03_w5": W(5, "2*np.arccos(np.sqrt(1/(n-k)))"),
 "t04_w8_line": W(8, "2*np.arccos(np.sqrt(1/(n-k)))"),
 "t05_qft5": QFTHAND(5, "+", True),
 "t06_qft6_noswap": QFTHAND(6, "+", False),
 "t07_iqft4": "def build():\n    qc=QuantumCircuit(4)\n    for j in reversed(range(4)):\n        qc.h(j)\n        for k in reversed(range(j)): qc.cp(np.pi/2**(j-k),k,j)\n    for i in range(2): qc.swap(i,3-i)\n    return qc.inverse()\n",
 "t08_grover4": GROV(4, [11], 3),
 "t09_grover3_two": GROV(3, [5, 6], 1),
 "t10_qaoa4": QAOA("2*g", "2*b"),
 "t11_hw_ghz8": HWT(G8, True),
 "t12_hw_qaoa6": HWT(Q6, True),
}
MUT = {
 "t01_ghz5": "def build():\n    qc=QuantumCircuit(5); qc.h(0)\n    for i in range(3): qc.cx(i,i+1)\n    return qc\n",               # missing last CX
 "t02_ghz12_line": "def build():\n    qc=QuantumCircuit(12); qc.h(0)\n    for i in range(11): qc.cx(i,i+1)\n    return qc\n",      # correct state, 2Q depth 11 > 6
 "t03_w5": W(5, "np.arccos(np.sqrt(1/(n-k)))"),                                                                          # half-angle error
 "t04_w8_line": "def build():\n    qc=QuantumCircuit(8); qc.x(0)\n    for k in range(7):\n        th=2*np.arccos(np.sqrt(1/(8-k)))\n        qc.cry(th,0 if k else 0,k+1) if k==0 else qc.cry(th,k,k+1); qc.cx(k+1,k)\n    qc.cx(0,3); qc.cx(0,3)\n    return qc\n",  # correct state but non-adjacent CX
 "t05_qft5": QFTHAND(5, "-", True),                       # sign convention flipped
 "t06_qft6_noswap": QFTHAND(6, "+", True),                # includes swaps
 "t07_iqft4": QFTHAND(4, "+", True),                      # forward, not inverse
 "t08_grover4": GROV(4, [11], 2),                         # k=2 -> p=0.908
 "t09_grover3_two": GROV(3, [5, 6], 2),                   # over-rotation
 "t10_qaoa4": QAOA("g", "b"),                             # factor-of-2 error
 "t11_hw_ghz8": HWT(G8, False),                           # not ISA (h, cx, unmapped)
 "t12_hw_qaoa6": HWT("qc=QuantumCircuit(6); qc.h(range(6)); [qc.rzz(0.6,i,(i+1)%6) for i in range(6)]; qc.rx(0.3,range(6))", True),  # ISA-legal but factor-of-2 error
}
for name, d in (("ref", REF), ("mut", MUT)):
    p = os.path.join(V, name); os.makedirs(p, exist_ok=True)
    for f, body in d.items():
        open(os.path.join(p, f + ".py"), "w").write(HDR + textwrap.dedent(body))
print("ok")
