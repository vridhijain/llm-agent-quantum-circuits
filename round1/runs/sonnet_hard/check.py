import sys, importlib, numpy as np
from common import *
from qiskit.quantum_info import Statevector
from qiskit import QuantumCircuit
mod=importlib.import_module(sys.argv[1]); r=mod.build(); qc=r['circuit']; outs=r['output_qubits']
print(qc.count_ops(), 'esp',esp(qc,outs))
edges=set(T['cz'].keys())
assert all(i.operation.name in('cz','rz','sx','x','id') for i in qc.data)
assert all(tuple(qc.find_bit(q).index for q in i.qubits) in edges for i in qc.data if i.operation.name=='cz')
used=sorted({qc.find_bit(q).index for i in qc.data for q in i.qubits}|set(outs))
mp={p:i for i,p in enumerate(used)}
sm=QuantumCircuit(len(used))
for i in qc.data: sm.append(i.operation,[mp[qc.find_bit(q).index] for q in i.qubits])
sv=Statevector(sm)
outs_orig=outs; outs=[mp[o] for o in outs]
exec(open('targets.py').read())
tgt=TARGETS[sys.argv[1]]
# reduce: marginalize: build full target on 133? use probabilities & amplitude extraction
n=len(outs); amps=np.asarray(sv.data)
# index of basis state with logical bits b: physical bits at outs
nz=np.nonzero(np.abs(amps)>1e-9)[0]
ov=0; used=0
for idx in nz:
    bits=[(idx>>o)&1 for o in outs]
    rest=idx
    for o in outs: rest&=~(1<<o)
    if rest!=0: print('ancilla dirty',abs(amps[idx])**2); continue
    k=sum(b<<i for i,b in enumerate(bits))
    ov+=np.conj(tgt[k])*amps[idx]
print('fidelity',abs(ov)**2)
