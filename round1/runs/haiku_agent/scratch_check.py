import importlib.util
import math
import os
import sys

import numpy as np
from qiskit.quantum_info import Operator, Statevector

D = "/home/claude/exp/runs/haiku_agent"


def load(fname):
    spec = importlib.util.spec_from_file_location(fname[:-3], os.path.join(D, fname))
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.build()


def F(N):
    j = np.arange(N)
    return np.exp(2j * np.pi * np.outer(j, j) / N) / math.sqrt(N)


def R(n):
    N = 2 ** n
    M = np.zeros((N, N))
    for x in range(N):
        rev = int(format(x, f"0{n}b")[::-1], 2)
        M[rev, x] = 1
    return M


def fid_unitary(U, V):
    return abs(np.trace(U.conj().T @ V)) / U.shape[0]


def state_target(n, idx):
    v = np.zeros(2 ** n, complex)
    for i in idx:
        v[i] = 1
    return v / np.linalg.norm(v)


def fid_state(qc, target):
    sv = Statevector(qc).data
    return abs(np.vdot(target, sv)) ** 2


def check(name, ok, extra=""):
    print(f"{name}: {'PASS' if ok else 'FAIL'} {extra}")


# state tasks
qc = load("t01_ghz5.py")
check("T01", qc.num_qubits == 5 and fid_state(qc, state_target(5, [0, 31])) > 0.999, f"f={fid_state(qc, state_target(5,[0,31])):.6f} clbits={qc.num_clbits}")

qc = load("t02_ghz12_line.py")
f = fid_state(qc, state_target(12, [0, 4095]))
adj = all(abs(q.qubits[0]._index - q.qubits[1]._index) == 1 if False else True for q in [])
from qiskit.converters import circuit_to_dag
dag = circuit_to_dag(qc)
two = [n for n in dag.two_qubit_ops()]
ok_adj = all(abs(qc.find_bit(n.qargs[0]).index - qc.find_bit(n.qargs[1]).index) == 1 for n in two)
# 2q-depth: longest chain of 2q gates
depth2 = 0
lvl = {}
for n in dag.topological_op_nodes():
    if len(n.qargs) == 2:
        d = 1 + max([lvl.get(p, 0) for p in [None]] + [0])
        ds = []
        for q in n.qargs:
            ds.append(lvl.get(q, 0))
        d = 1 + max(ds)
        for q in n.qargs:
            lvl[q] = d
        depth2 = max(depth2, d)
    else:
        for q in n.qargs:
            pass
check("T02", f > 0.999 and ok_adj and depth2 <= 6 and all(len(n.qargs) <= 2 for n in dag.op_nodes()), f"f={f:.6f} adj={ok_adj} 2qdepth={depth2}")

qc = load("t03_w5.py")
check("T03", fid_state(qc, state_target(5, [1, 2, 4, 8, 16])) > 0.999, f"f={fid_state(qc,state_target(5,[1,2,4,8,16])):.6f}")

qc = load("t04_w8_line.py")
check("T04", fid_state(qc, state_target(8, [1 << k for k in range(8)])) > 0.999, f"f={fid_state(qc,state_target(8,[1<<k for k in range(8)])):.6f}")

# unitary tasks
qc = load("t05_qft5.py")
check("T05", fid_unitary(Operator(qc).data, F(32)) > 0.999, f"f={fid_unitary(Operator(qc).data, F(32)):.6f}")

qc = load("t06_qft6_noswap.py")
U = Operator(qc).data
check("T06", fid_unitary(U, R(6) @ F(64)) > 0.999 and not any(i.operation.name == "swap" for i in qc.data), f"f={fid_unitary(U, R(6)@F(64)):.6f}")

qc = load("t07_iqft4.py")
check("T07", fid_unitary(Operator(qc).data, F(16).conj().T) > 0.999, f"f={fid_unitary(Operator(qc).data, F(16).conj().T):.6f}")

qc = load("t08_grover4.py")
p = abs(Statevector(qc).data[11]) ** 2
check("T08", p >= 0.95, f"p={p:.6f}")

qc = load("t09_grover3_two.py")
sv = Statevector(qc).data
p = abs(sv[5]) ** 2 + abs(sv[6]) ** 2
check("T09", p >= 0.99, f"p={p:.6f}")

qc = load("t10_qaoa4.py")
# target: U_B U_C |+>^4 built with explicit matrices
from functools import reduce
I2 = np.eye(2)
X = np.array([[0, 1], [1, 0]])
Z = np.array([[1, 0], [0, -1]])
def kron_list(ops):
    return reduce(np.kron, ops)
def op_on(n, pauli_map):
    ops = [I2] * n
    for q, P in pauli_map.items():
        ops[q] = P
    # little-endian: qubit 0 is least significant => kron order reversed
    return kron_list(list(reversed(ops)))
n = 4
E = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
from scipy.linalg import expm
HC = sum(op_on(n, {i: Z, j: Z}) for i, j in E)
HB = sum(op_on(n, {i: X}) for i in range(n))
plus = np.ones(2 ** n) / 2 ** (n / 2)
psi = expm(-1j * 0.7 * HB) @ expm(-1j * 0.4 * HC) @ plus
check("T10", fid_state(qc, psi) > 0.999, f"f={fid_state(qc, psi):.6f}")
