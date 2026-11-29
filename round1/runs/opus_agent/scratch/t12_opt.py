import pickle, math, collections, networkx as nx
from networkx.algorithms import isomorphism
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
b=FakeTorino(); t=b.target
G=nx.Graph()
for (u,v),p in t['cz'].items():
    if p.error<0.5: G.add_edge(u,v)
g,be=0.6,0.3
sols=pickle.load(open('scratch/sols9.pkl','rb'))
shapes={'path6':[(0,1),(1,2),(2,3),(3,4),(4,5)],'T_a':[(0,1),(1,2),(2,3),(3,4),(2,5)],'T_b':[(0,1),(1,2),(2,3),(1,4),(4,5)]}
def build_logical(hc,path,f,mode):
    ring={frozenset((hc[i],hc[(i+1)%6])) for i in range(6)}
    par={sum(1<<w for w in e):e for e in ring}
    fwd=list(path)
    frames=[list(f)]
    fr=list(f)
    for c,tt in fwd:
        fr[tt]^=fr[c]; frames.append(list(fr))
    # occurrences of each parity: (step, wire)
    occ=collections.defaultdict(list)
    for s,fr in enumerate(frames):
        for w,r in enumerate(fr):
            if r in par: occ[r].append((s,w))
    choice={r:(occ[r][0] if mode==0 else occ[r][-1]) for r in par}
    qc=QuantumCircuit(6); qc.h(range(6))
    for s in range(len(frames)):
        if s>0: qc.cx(*fwd[s-1])
        for r,(ss,w) in choice.items():
            if ss==s: qc.rz(2*g,w)
    qc.rx(2*be,range(6))
    assert frames[-1]==[1<<i for i in range(6)]
    return qc
cands=[]
for k,S in sols.items():
    for hc,path,f in S:
        for mode in (0,1):
            L=build_logical(hc,path,f,mode)
            tq=transpile(L,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=1)
            ops=tq.count_ops()
            if ops.get('cz',0)!=9: continue
            sxq=collections.Counter(); czq=collections.Counter()
            for inst in tq.data:
                qs=tuple(tq.find_bit(x).index for x in inst.qubits)
                if inst.operation.name in('sx','x'): sxq[qs[0]]+=1
                if inst.operation.name=='cz': czq[frozenset(qs)]+=1
            cands.append((k,hc,path,f,mode,sxq,czq,ops.get('sx',0)))
print(len(cands), collections.Counter(c[-1] for c in cands))
best=[]
for k,E in shapes.items():
    H=nx.Graph(E)
    GM=isomorphism.GraphMatcher(G,H)
    embs=[{v:u for u,v in m.items()} for m in GM.subgraph_monomorphisms_iter()]
    for c in cands:
        if c[0]!=k: continue
        _,hc,path,f,mode,sxq,czq,nsx=c
        for m in embs:
            lw=0
            for e,cnt in czq.items():
                a,bb=tuple(e); lw+=cnt*-math.log(1-t['cz'][(m[a],m[bb])].error)
            for q,cnt in sxq.items(): lw+=cnt*-math.log(1-t['sx'][(m[q],)].error)
            best.append((math.exp(-lw),k,hc,path,f,mode,[m[i] for i in range(6)],nsx))
best.sort(key=lambda x:-x[0])
for x in best[:6]: print(x)
pickle.dump(best[:50],open('scratch/best12.pkl','wb'))
