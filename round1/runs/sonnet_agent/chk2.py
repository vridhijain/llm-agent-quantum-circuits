import numpy as np, importlib
from qiskit import QuantumCircuit
from qiskit.quantum_info import Statevector
from hw import esp,edges
for name in ['t11_hw_ghz8','t12_hw_qaoa6']:
    r=importlib.import_module(name).build(); qc=r['circuit']; out=r['output_qubits']
    print(name,qc.num_qubits,qc.count_ops(),out,esp(qc))
    used=sorted({qc.find_bit(q).index for i in qc.data for q in i.qubits})
    for i in qc.data:
        if i.operation.name=='cz':
            assert tuple(qc.find_bit(q).index for q in i.qubits) in edges
    m={p:k for k,p in enumerate(used)}
    s=QuantumCircuit(len(used))
    for i in qc.data: s.append(i.operation,[m[qc.find_bit(q).index] for q in i.qubits])
    sv=Statevector(s); 
    # target in logical space, embed
    n=len(out)
    if name.startswith('t11'):
        t=np.zeros(2**len(used),complex)
        idx=lambda bits: sum(1<<m[out[i]] for i in range(n) if bits[i])
        t[0]=t[idx([1]*n)]=2**-.5
    else:
        from scipy.linalg import expm
        X=np.array([[0,1],[1,0]]);Z=np.diag([1,-1]);I=np.eye(2)
        def op(mm,i):
            r=np.array([[1]])
            for k in range(6): r=np.kron(mm if k==i else I,r)
            return r
        C=sum(op(Z,i)@op(Z,(i+1)%6) for i in range(6)); B=sum(op(X,i) for i in range(6))
        psi=expm(-1j*.3*B)@expm(-1j*.6*C)@(np.ones(64)/8)
        t=np.zeros(2**len(used),complex)
        for x in range(64):
            full=sum(1<<m[out[i]] for i in range(6) if x>>i&1); t[full]=psi[x]
    print('fid',abs(np.vdot(t,sv.data))**2)
