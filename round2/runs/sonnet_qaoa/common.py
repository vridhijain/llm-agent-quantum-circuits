import random, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.transpiler import CouplingMap
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit.quantum_info import Statevector, state_fidelity
G,B=-0.3,0.35
E12=[[0,1],[0,6],[0,11],[1,6],[1,9],[2,4],[2,8],[2,10],[3,5],[3,9],[3,10],[4,7],[4,9],[5,6],[5,10],[7,8],[7,11],[8,11]]
E20=[[0,3],[0,4],[0,17],[1,10],[1,13],[1,18],[2,5],[2,6],[2,11],[3,8],[3,15],[4,6],[4,12],[5,12],[5,17],[6,10],[7,11],[7,14],[7,16],[8,15],[8,18],[9,10],[9,14],[9,19],[11,16],[12,19],[13,15],[13,18],[14,16],[17,19]]
def textbook(n,E):
    qc=QuantumCircuit(n); qc.h(range(n))
    for i,j in E: qc.rzz(2*G,i,j)
    qc.rx(2*B,range(n)); return qc
be=FakeTorino(); tg=be.target
BASIS=['cz','rz','sx','x']
def esp(qc,outs):
    p=1.0
    for ci in qc.data:
        nm=ci.operation.name
        if nm in('rz','barrier'): continue
        q=tuple(qc.find_bit(x).index for x in ci.qubits)
        e=tg[nm][q].error or 0
        p*=1-e
    for o in outs: p*=1-(tg['measure'][(o,)].error or 0)
    return p
def check(qc,outs,n,E):
    used=sorted({qc.find_bit(x).index for ci in qc.data for x in ci.qubits}|set(outs))
    assert len(used)<=24,len(used)
    m={q:i for i,q in enumerate(used)}
    c=QuantumCircuit(len(used))
    for ci in qc.data: c.append(ci.operation,[m[qc.find_bit(x).index] for x in ci.qubits])
    sv=Statevector(c)
    # reorder: logical i at outs[i]
    ref=Statevector(textbook(n,E))
    # build target embedded
    full=np.zeros(2**len(used),complex)
    r=ref.data
    pos=[m[o] for o in outs]
    for k in range(2**n):
        idx=sum(((k>>i)&1)<<pos[i] for i in range(n))
        full[idx]=r[k]
    return abs(np.vdot(full,sv.data))**2, len(used)
def region(cm_edges,start,size,rng):
    adj={}
    for a,b in cm_edges: adj.setdefault(a,set()).add(b); adj.setdefault(b,set()).add(a)
    S={start}
    while len(S)<size:
        fr=[v for s in S for v in adj[s] if v not in S]
        S.add(rng.choice(fr))
    return sorted(S)
def run(n,E,size,trials,seeds,rng):
    base=textbook(n,E)
    edges=[tuple(e) for e in be.coupling_map.get_edges()]
    best=(0,None,None)
    for t in range(trials):
        S=region(edges,rng.randrange(133),size,rng)
        m={q:i for i,q in enumerate(S)}
        sub=[(m[a],m[b]) for a,b in edges if a in m and b in m]
        cm=CouplingMap(sub)
        for s in range(seeds):
            try: tc=transpile(base,coupling_map=cm,basis_gates=BASIS,optimization_level=3,seed_transpiler=s)
            except Exception as e: continue
            # relabel
            out=QuantumCircuit(133)
            for ci in tc.data: out.append(ci.operation,[S[tc.find_bit(x).index] for x in ci.qubits])
            lay=tc.layout.final_index_layout()
            outs=[S[l] for l in lay[:n]]
            # layout.final_index_layout maps virtual->physical incl routing
            p=esp(out,outs)
            if p>best[0]: best=(p,out,outs); print(t,s,p,flush=True)
    return best
