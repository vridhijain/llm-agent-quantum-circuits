import numpy as np
from qiskit.quantum_info import Statevector
from qiskit import QuantumCircuit
exec(open('targets.py').read())
def fid(full,outs,name='h2_hw_qaoa_cube'):
    used=sorted({full.find_bit(q).index for i in full.data for q in i.qubits}|set(outs))
    mp={p:i for i,p in enumerate(used)}
    sm=QuantumCircuit(len(used))
    for i in full.data: sm.append(i.operation,[mp[full.find_bit(q).index] for q in i.qubits])
    a=Statevector(sm).data; tgt=TARGETS[name]; ov=0; dirty=0
    for idx in np.nonzero(abs(a)>1e-9)[0]:
        rest=idx
        for o in outs: rest&=~(1<<mp[o])
        if rest: dirty+=abs(a[idx])**2; continue
        k=sum(((idx>>mp[o])&1)<<i for i,o in enumerate(outs)); ov+=np.conj(tgt[k])*a[idx]
    return abs(ov)**2,dirty
