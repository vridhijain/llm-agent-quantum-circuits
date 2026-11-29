import numpy as np, math
from qiskit_ibm_runtime.fake_provider import FakeTorino
_T=None
def target():
    global _T
    if _T is None: _T=FakeTorino().target
    return _T
def esp(qc, outs):
    t=target(); p=1.0
    for ins in qc.data:
        name=ins.operation.name
        if name in ('barrier',): continue
        qs=tuple(qc.find_bit(q).index for q in ins.qubits)
        e=t[name][qs].error or 0.0
        p*=1-e
    for q in outs: p*=1-t['measure'][(q,)].error
    return p
def weights():
    t=target()
    cz={}
    for qs,pr in t['cz'].items():
        a,b=qs; e=pr.error
        k=(min(a,b),max(a,b))
        cz[k]=min(cz.get(k,1),e)
    sx={q[0]:t['sx'][q].error for q in t['sx']}
    ro={q[0]:t['measure'][q].error for q in t['measure']}
    return cz,sx,ro

def compact_state(qc, outs):
    """Simulate only touched qubits; return statevector in logical order (outs[i]=logical i) and check others |0>."""
    from qiskit import QuantumCircuit
    from qiskit.quantum_info import Statevector
    used=sorted({qc.find_bit(q).index for ins in qc.data for q in ins.qubits} | set(outs))
    others=[q for q in used if q not in outs]
    order=list(outs)+others
    idx={p:i for i,p in enumerate(order)}
    small=QuantumCircuit(len(order))
    for ins in qc.data:
        small.append(ins.operation,[idx[qc.find_bit(q).index] for q in ins.qubits])
    sv=Statevector(small).data
    n=len(outs); m=len(others)
    sv=sv.reshape(2**m,2**n)
    anc_leak=1-np.linalg.norm(sv[0])**2
    return sv[0], anc_leak
def fidelity(qc,outs,psi):
    v,leak=compact_state(qc,outs)
    return abs(np.vdot(psi,v))**2, leak
def isa_check(qc):
    t=target()
    assert qc.num_qubits==133
    for ins in qc.data:
        n=ins.operation.name
        assert n in ('cz','rz','sx','x','id'), n
        qs=tuple(qc.find_bit(q).index for q in ins.qubits)
        assert qs in t[n], (n,qs)
    return True
