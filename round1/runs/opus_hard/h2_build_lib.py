import numpy as np, itertools
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Optimize1qGatesDecomposition
CUBE=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
EV={(1<<a)|(1<<b):i for i,(a,b) in enumerate(CUBE)}
G,B=0.5,0.25
def parse(line):
    tok=line.split(); i=tok.index('LAB'); j=tok.index('PATH')
    lab=list(map(int,tok[i+1:j])); mv=[tuple(map(int,x.split('>'))) for x in tok[j+1:]]
    return lab,mv
def logical_circuit(lab,mv,choice=None):
    """lab[w]=logical index held by wire w at end. mv: reversed-time moves (c,t). returns circuit on 8 wires, output map"""
    vals=[1<<lab[w] for w in range(8)]
    hist=[list(vals)]
    for c,t in mv:
        vals[t]^=vals[c]; hist.append(list(vals))
    # real time: hist reversed; real step k applies mv[D-1-k]
    D=len(mv); real_states=hist[::-1]; real_moves=mv[::-1]
    # visits: (time index, wire) per edge
    visits={}
    for k,st in enumerate(real_states):
        for w,v in enumerate(st):
            if v in EV: visits.setdefault(EV[v],[]).append((k,w))
    # dedupe: same wire consecutive same value counts once
    choice=choice or {}
    place={}
    for e,vs in visits.items(): place.setdefault(vs[choice.get(e,0)%len(vs)],[]).append(e)
    qc=QuantumCircuit(8)
    qc.h(range(8))
    for k in range(D+1):
        for w in range(8):
            for e in place.get((k,w),[]): qc.rz(2*G,w)
        if k<D:
            c,t=real_moves[k]; qc.cx(c,t)
    qc.rx(2*B,range(8))
    outs=[lab.index(i) for i in range(8)]  # wire holding logical i
    return qc, outs, visits
def native(qc, phys):
    """map 8-wire circuit to 133-qubit native circuit"""
    big=QuantumCircuit(133)
    for ins in qc.data:
        qs=[phys[qc.find_bit(q).index] for q in ins.qubits]
        n=ins.operation.name
        if n=='cx':
            c,t=qs; big.h(t); big.cz(c,t); big.h(t)
        else: big.append(ins.operation,qs)
    pm=PassManager([Optimize1qGatesDecomposition(basis=['rz','sx','x'])])
    return pm.run(big)
