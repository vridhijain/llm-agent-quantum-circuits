"""H2: QAOA p=1 on the cube graph via a CNOT parity network (phase-polynomial synthesis).

Key tricks:
 * |+>^8 is invariant under any CNOT network, so the network may start from an arbitrary
   linear basis of the x-variables "for free".
 * Each rz(2*gamma) is applied on a wire at a moment when it holds the parity x_i^x_j of a cube edge.
 * The 18-CNOT network below (found by beam search / IDA*) runs on an 8-qubit heavy-hex subtree with
   no SWAPs; at the end each wire holds a single x_k again, then rx(2*beta) is applied.
"""
from qiskit import QuantumCircuit
from qiskit.transpiler import PassManager
from qiskit.transpiler.passes import Optimize1qGatesDecomposition

CUBE=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
GAMMA,BETA=0.5,0.25
# reversed-time network description: LAB[w] = logical qubit held by wire w at the end,
# MOVES = CNOTs (control>target) listed in reverse time order.
SOLUTION="LAB 0 2 6 1 5 4 7 3 PATH 3>6 4>5 3>4 2>3 1>2 3>2 1>7 0>1 1>2 3>4 7>1 5>4 4>3 3>2 6>3 3>2 4>3 1>2"
PHYS=[28, 29, 30, 31, 32, 33, 18, 36]   # wire -> physical qubit on FakeTorino
CHOICE={}  # optional: edge index -> which visit gets the rz

def _parse(line):
    tok=line.split(); i=tok.index('LAB'); j=tok.index('PATH')
    lab=list(map(int,tok[i+1:j])); mv=[tuple(map(int,x.split('>'))) for x in tok[j+1:]]
    return lab,mv

def _logical(lab,mv,choice):
    EV={(1<<a)|(1<<b):k for k,(a,b) in enumerate(CUBE)}
    vals=[1<<lab[w] for w in range(8)]; hist=[list(vals)]
    for c,t in mv:
        vals[t]^=vals[c]; hist.append(list(vals))
    D=len(mv); states=hist[::-1]; moves=mv[::-1]
    visits={}
    for k,st in enumerate(states):
        for w,v in enumerate(st):
            if v in EV: visits.setdefault(EV[v],[]).append((k,w))
    assert len(visits)==12
    place={}
    for e,vs in visits.items(): place.setdefault(vs[choice.get(e,0)%len(vs)],[]).append(e)
    qc=QuantumCircuit(8); qc.h(range(8))
    for k in range(D+1):
        for w in range(8):
            for e in place.get((k,w),[]): qc.rz(2*GAMMA,w)
        if k<D:
            c,t=moves[k]; qc.cx(c,t)
    qc.rx(2*BETA,range(8))
    outs=[lab.index(i) for i in range(8)]
    return qc,outs

def _build_from_network():
    lab,mv=_parse(SOLUTION)
    qc,outs=_logical(lab,mv,CHOICE)
    big=QuantumCircuit(133)
    for ins in qc.data:
        qs=[PHYS[qc.find_bit(q).index] for q in ins.qubits]
        if ins.operation.name=='cx':
            c,t=qs; big.h(t); big.cz(c,t); big.h(t)
        else:
            big.append(ins.operation,qs)
    big=PassManager([Optimize1qGatesDecomposition(basis=['rz','sx','x'])]).run(big)
    return {"circuit":big,"output_qubits":[PHYS[o] for o in outs]}


# sx-reduced version: the network above, converted to native gates, then 2 sx gates were removed by
# re-optimising all rz angles numerically (adjoint-gradient L-BFGS, fidelity 1-1e-15). Wire i = logical qubit i.
OUT_PHYS=[28, 31, 29, 36, 33, 32, 30, 18]
REDUCED=[('rz', 7, 1.5707963267948943), ('sx', 7), ('rz', 0, 1.5707963267948943), ('sx', 0), ('rz', 2, 1.570796326794892), ('sx', 2), ('rz', 6, 1.5707963267948941), ('sx', 6), ('rz', 6, -2.1415926536833303), ('sx', 6), ('rz', 2, 2.5707963265389515), ('rz', 6, 1.5707963277983261), ('cz', 2, 6), ('rz', 2, 1.5707963265389526), ('sx', 2), ('rz', 1, 1.5707963267948908), ('sx', 1), ('rz', 1, -2.141592653873515), ('sx', 1), ('rz', 5, 1.5707963267948926), ('sx', 5), ('rz', 5, 1.5707963286113154), ('rz', 1, 1.5707963278783938), ('cz', 5, 1), ('rz', 1, 1.5707963278783923), ('sx', 1), ('rz', 1, 2.5707963268950826), ('rz', 6, 1.0034299797139428e-09), ('cz', 1, 6), ('rz', 6, 1.5707963277983252), ('sx', 6), ('rz', 6, -2.141592654847011), ('sx', 6), ('rz', 1, 1.5707963268950815), ('sx', 1), ('rz', 7, 1.570796326802127), ('rz', 1, 1.570731008253588), ('cz', 7, 1), ('rz', 7, 1.5707963268021263), ('sx', 7), ('rz', 1, 1.570731008253589), ('sx', 1), ('rz', 1, 1.5707963264634794), ('rz', 6, 1.5707963225399306), ('cz', 1, 6), ('rz', 6, 1.5707963225399326), ('sx', 6), ('rz', 6, -2.1415926557657476), ('sx', 6), ('rz', 1, 1.5707963264634823), ('sx', 1), ('rz', 5, 1.8164181529808697e-09), ('rz', 1, 1.5707963266424911), ('cz', 5, 1), ('rz', 1, 1.5707963266424891), ('sx', 1), ('rz', 5, 1.5707963286113167), ('sx', 5), ('rz', 4, 1.5707963267948937), ('sx', 4), ('rz', 4, 2.5707963268036087), ('rz', 5, 1.5707963191520928), ('cz', 4, 5), ('rz', 5, 1.570796319152094), ('sx', 5), ('rz', 5, -2.1415926520727977), ('sx', 5), ('rz', 1, 1.5707963282704893), ('rz', 5, 1.570796339658915), ('cz', 1, 5), ('rz', 5, 1.5707963396589162), ('sx', 5), ('rz', 5, -2.1415926537245276), ('sx', 5), ('rz', 4, 1.5707963268036134), ('sx', 4), ('rz', 3, 1.5707963267948952), ('sx', 3), ('rz', 3, 2.5707963268222453), ('rz', 2, 1.5707963211939013), ('cz', 3, 2), ('rz', 2, 1.5707963211938996), ('sx', 2), ('rz', 2, 1.570796329023536), ('rz', 6, 1.570796330476241), ('cz', 2, 6), ('rz', 2, 1.5707963290235394), ('sx', 2), ('rz', 0, 1.9277284328941973), ('rz', 2, 1.820796326161346), ('cz', 0, 2), ('rz', 0, 1.9277284328942002), ('rz', 0, -2.284660547490495), ('rz', 2, 1.8207963261613478), ('sx', 2), ('rz', 6, 1.570796330476243), ('sx', 6), ('rz', 6, -2.1415926507499554), ('sx', 6), ('rz', 1, 1.4755914106280257e-09), ('rz', 6, 1.5707963213114162), ('cz', 1, 6), ('rz', 6, 1.5707963213114162), ('sx', 6), ('rz', 6, -2.141592653869841), ('sx', 6), ('rz', 1, 1.5707963282704864), ('sx', 1), ('rz', 3, 1.570796326822252), ('sx', 3), ('rz', 2, 1.570796326443478), ('rz', 3, 1.570796333696467), ('cz', 2, 3), ('rz', 2, -3.5141704961390777e-10), ('rz', 6, 1.5707963298095502), ('cz', 2, 6), ('rz', 2, 1.5707963264434794), ('sx', 2), ('rz', 2, -2.6415926541370007), ('sx', 2), ('rz', 6, 1.570796329809551), ('sx', 6), ('rz', 6, 1.5707963261864508), ('rz', 1, 1.570796323923249), ('cz', 6, 1), ('rz', 6, 1.5707963261864486), ('sx', 6), ('rz', 6, -2.6415926645043397), ('sx', 6), ('rz', 1, 1.5707963239232476), ('sx', 1), ('rz', 1, 1.57079632659588), ('rz', 5, 1.57079631652451), ('cz', 1, 5), ('rz', 1, -1.990157656730024e-10), ('rz', 7, 1.570861648256442), ('cz', 1, 7), ('rz', 7, 2.0708616482564386), ('sx', 7), ('rz', 1, 1.5707963265958813), ('sx', 1), ('rz', 1, -2.6415926549566713), ('sx', 1), ('rz', 5, 1.5707963165245102), ('sx', 5), ('rz', 5, 1.5707963268474716), ('rz', 4, 1.570796331998315), ('cz', 5, 4), ('rz', 5, 1.5707963268474727), ('sx', 5), ('rz', 5, -2.6415926466977817), ('sx', 5), ('rz', 4, 2.0707963319983134), ('sx', 4), ('rz', 3, 2.07079633369647), ('sx', 3), ('rz', 0, 8.437303904108302e-09), ('rz', 1, 1.5707963273763144), ('rz', 2, 1.5707963277103456), ('rz', 3, 1.5707963267076224), ('rz', 4, 1.5707963268603784), ('rz', 5, 1.5707963264395333), ('rz', 6, 1.570796328035593), ('rz', 7, 1.5707963266534017)]

def build():
    qc=QuantumCircuit(133)
    for op in REDUCED:
        if op[0]=='rz': qc.rz(op[2],OUT_PHYS[op[1]])
        elif op[0]=='sx': qc.sx(OUT_PHYS[op[1]])
        elif op[0]=='x': qc.x(OUT_PHYS[op[1]])
        else: qc.cz(OUT_PHYS[op[1]],OUT_PHYS[op[2]])
    return {"circuit":qc,"output_qubits":list(OUT_PHYS)}
