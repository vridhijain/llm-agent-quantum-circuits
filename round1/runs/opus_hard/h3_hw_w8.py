import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector

# Physical path chosen from FakeTorino calibration (readout + cz + sx weighted search)
PATH=[29, 28, 27, 17, 8, 7, 6, 5]
# Numerically optimised angles for a 13-CZ / 36-SX skeleton (first split 1 CZ, then 6 two-CZ splits along a path)
PARAMS=[0.860556209181949, -2.051147267644932, -2.884147539137084, -3.864326858235376, 1.965130267795204, 2.59342000226928, 0.166311677521836, 1.441970112369454, 1.073163273741945, 2.733641654535556, 2.570185554297913, -3.124386673326368, 2.167873565623306, -2.930567695846612, 1.185237228557847, -2.037915250790407, 2.951472045981289, 0.257303472710554, -1.019670773742928, -1.090445353594078, -2.963654318447495, -2.121921985945592, 1.958393008873978, 1.308014940477363, 0.221285022082028, -0.052721884106792, 3.124062163134476, 3.404374066418729, 1.165794425003102, 1.623518120661484, 1.991330620202385, -0.538219098683561, -1.493697638342486, 1.828408250996564, 0.159305906452974, -1.032577284641945, -0.088999574866589, 2.883980706770976, 4.248741392773169, -0.72293096710787, 1.035054741243864, -1.000298941528794, 0.592504564217326, -0.847865314171009, -0.680977997901839, 2.571095155287518, -2.094395126795973, 1.991197115731445, -2.69147236518, 3.217229803609154, 1.803891867329022, -0.420400771114777, 2.365520433794977, -1.646433547361521, -0.955316587622416, -2.047507949382058, -0.569757495279154, 2.663477597433657, -1.692424914824836, -2.664881044514745, -0.599718168574823, -1.092681479403428, -2.356194574339554, -0.109257373845338, -0.595277598068167, 2.269735881239411, -0.698939409094274, 2.777879463126466, -1.461538835394152, -2.478745825278097]

def _skeleton(n=8):
    czs=[(1,0)]
    for i in range(1,n-1): czs+=[(i,i+1),(i+1,i)]
    budget=[1,2]+[1]*(n-2)
    for k,(a,b) in enumerate(czs):
        for q in (a,b):
            if k==0: budget.append(1); continue
            if (a,b)==(q,q+1): v=2
            elif (a,b)==(q+1,q): v=1
            elif (a,b)==(q-1,q): v=1
            else: v=0 if q<n-1 else 1
            budget.append(v)
    ops=[]; bq=[]
    for q in range(n): ops.append(('b',len(bq))); bq.append(q)
    for a,b in czs:
        ops.append(('cz',a,b))
        for q in (a,b): ops.append(('b',len(bq))); bq.append(q)
    return ops,bq,budget

def _logical():
    ops,bq,budget=_skeleton()
    offs=[];o=0
    for b in budget: offs.append(o); o+=b+1
    qc=QuantumCircuit(8)
    for op in ops:
        if op[0]=='cz': qc.cz(op[1],op[2]); continue
        bi=op[1]; b=budget[bi]; q=bq[bi]
        if b==0: continue
        p=PARAMS[offs[bi]:offs[bi]+b+1]
        qc.rz(p[0],q)
        for k in range(b): qc.sx(q); qc.rz(p[k+1],q)
    # phase correction so all weight-1 amplitudes are real positive
    sv=Statevector(qc).data
    for k in range(8):
        qc.rz(-float(np.angle(sv[1<<k])),k)
    return qc

def build():
    small=_logical()
    qc=QuantumCircuit(133)
    for ins in small.data:
        qc.append(ins.operation,[PATH[small.find_bit(q).index] for q in ins.qubits])
    return {"circuit":qc,"output_qubits":list(PATH)}
