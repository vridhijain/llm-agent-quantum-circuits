from qiskit_ibm_runtime.fake_provider import FakeTorino
import numpy as np
T = FakeTorino().target
def err(name,q):
    p=T[name].get(tuple(q)); return (p.error if p and p.error is not None else 0.0)
def esp(qc,outs):
    v=1.0
    for inst in qc.data:
        n=inst.operation.name
        if n in('rz','id','barrier'):
            if n=='id': v*=1-err('id',[qc.find_bit(inst.qubits[0]).index]) if 'id' in T.operation_names else 1
            continue
        qs=[qc.find_bit(q).index for q in inst.qubits]
        v*=1-err(n,qs)
    for o in outs: v*=1-err('measure',[o])
    return v
