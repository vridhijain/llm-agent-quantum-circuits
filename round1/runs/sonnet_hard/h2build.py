import math
from common import *
from qiskit import QuantumCircuit, transpile
import numpy as np
SW=np.array([[1,0,0,0],[0,0,1,0],[0,1,0,0],[0,0,0,1]],dtype=complex)
E=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
from qiskit.synthesis import TwoQubitBasisDecomposer
from qiskit.circuit.library import CZGate
from qiskit.quantum_info import Operator
_dec=TwoQubitBasisDecomposer(CZGate())
def _apply(qc,u,v,kind):
    s=QuantumCircuit(2)
    if kind in('zz','zzswap'): s.rzz(1.0,0,1)
    if kind in('zzswap','swap'): s.swap(0,1)
    d=_dec(Operator(s).data)
    qc.compose(d,qubits=[u,v],inplace=True)
def circuit_from_ops(ops, final_pl, init_pl=None):
    """ops from h2search; returns (compact circuit on 133 qubits (logical physical), outs). Build on physical-index qubits."""
    qc=QuantumCircuit(133)
    occ={}  # node -> logical
    if init_pl:
        for l,n in enumerate(init_pl): occ[n]=l; qc.h(n)
    def place(n,l):
        occ[n]=l; qc.h(n)
    for op in ops:
        kind=op[0]
        if kind in('zz','zzswap'):
            u,v=op[1],op[2]
            if len(op)>3:
                if op[3]=='new': c=op[4]; place(v,c)     # a at u already; c new at v
                else: x,y=op[4],op[5]; place(u,x); place(v,y)
            _apply(qc,u,v,kind)
            if kind=='zzswap':
                occ[u],occ[v]=occ[v],occ[u]
        elif kind=='swap':
            u,v=op[1],op[2]; _apply(qc,u,v,'swap'); occ[u],occ[v]=occ[v],occ[u]
        elif kind=='move':
            u,v=op[1],op[2]; qc.cx(u,v); qc.cx(v,u); occ[v]=occ.pop(u)
    outs=[None]*8
    for n,l in occ.items(): outs[l]=n; qc.rx(0.5,n)
    return qc,outs
def finish(qc,outs):
    used=sorted({qc.find_bit(q).index for i in qc.data for q in i.qubits})
    mp={p:i for i,p in enumerate(used)}
    sm=QuantumCircuit(len(used))
    for i in qc.data: sm.append(i.operation,[mp[qc.find_bit(q).index] for q in i.qubits])
    t=transpile(sm,basis_gates=['cz','rz','sx','x'],optimization_level=1,seed_transpiler=0)
    full=QuantumCircuit(133); full.compose(t,qubits=used,inplace=True)
    return full
