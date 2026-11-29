import importlib.util, sys, math, numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from qiskit_ibm_runtime.fake_provider import FakeTorino
t=FakeTorino().target
def load(name):
    spec=importlib.util.spec_from_file_location(name,"/home/claude/exp/runs/opus_agent/"+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.build()
def analyze(d, target):
    qc=d["circuit"]; out=d["output_qubits"]
    assert qc.num_qubits==133 and qc.num_clbits==0
    used=set(); score=1.0
    for inst in qc.data:
        name=inst.operation.name; qs=tuple(qc.find_bit(b).index for b in inst.qubits)
        assert name in ('cz','rz','sx','x','id'), name
        if name=='cz': assert qs in t['cz'] and t['cz'][qs].error<0.5, qs
        e=t[name][qs].error or 0.0; score*=1-e; used|=set(qs)
    used=sorted(used); extra=[q for q in used if q not in out]
    idx={q:i for i,q in enumerate(out+extra)}
    small=QuantumCircuit(len(idx))
    for inst in qc.data:
        small.append(inst.operation,[idx[qc.find_bit(b).index] for b in inst.qubits])
    sv=Statevector(small).data
    n=len(out); m=len(extra)
    full=np.zeros(2**(n+m),complex); full[:2**n]=target/np.linalg.norm(target)
    f=abs(np.vdot(full,sv))**2
    print("ops",qc.count_ops(),"fid",f,"score",score)
name=sys.argv[1]; d=load(name)
if name.startswith("t11"):
    tg=np.zeros(256); tg[0]=tg[255]=1
else:
    from scipy.linalg import expm
    Z=np.diag([1,-1]);X=np.array([[0,1],[1,0]]);I=np.eye(2); n=6
    def op(dd):
        mm=np.array([[1]])
        for i in reversed(range(n)): mm=np.kron(mm,dd.get(i,I))
        return mm
    E=[(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)]
    C=sum(op({i:Z,j:Z}) for i,j in E); B=sum(op({i:X}) for i in range(n))
    tg=expm(-1j*0.3*B)@expm(-1j*0.6*C)@(np.ones(64)/8)
analyze(d,tg)
