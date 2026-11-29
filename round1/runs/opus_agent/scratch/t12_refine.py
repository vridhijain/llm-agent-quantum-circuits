import pickle, math, collections, itertools, random
exec(open('scratch/t12_opt.py').read().split('cands=[]')[0])
best=pickle.load(open('scratch/best12.pkl','rb'))
def build2(hc,path,f,choice_idx):
    ring={frozenset((hc[i],hc[(i+1)%6])) for i in range(6)}
    par=sorted(sum(1<<w for w in e) for e in ring)
    fwd=list(path); frames=[list(f)]; fr=list(f)
    for c,tt in fwd: fr[tt]^=fr[c]; frames.append(list(fr))
    occ=collections.defaultdict(list)
    for s,fr in enumerate(frames):
        for w,r in enumerate(fr):
            if r in par: occ[r].append((s,w))
    return par,occ,fwd,frames
def make(fwd,frames,choice):
    qc=QuantumCircuit(6); qc.h(range(6))
    for s in range(len(frames)):
        if s>0: qc.cx(*fwd[s-1])
        for r,(ss,w) in choice.items():
            if ss==s: qc.rz(2*g,w)
    qc.rx(2*be,range(6)); return qc
def phys_score(tq,emb):
    lw=0
    for inst in tq.data:
        qs=tuple(emb[tq.find_bit(x).index] for x in inst.qubits); e=t[inst.operation.name][qs].error or 0
        lw+=-math.log(1-e)
    return math.exp(-lw)
seenk=set(); results=[]
for x in best[:30]:
    sc,k,hc,path,f,mode,emb,nsx=x
    key=(tuple(path),tuple(emb))
    if key in seenk: continue
    seenk.add(key)
    par,occ,fwd,frames=build2(hc,path,f,None)
    combos=list(itertools.product(*[occ[r] for r in par]))
    random.seed(0); random.shuffle(combos)
    bb=None
    for cmb in combos[:150]:
        L=make(fwd,frames,dict(zip(par,cmb)))
        tq=transpile(L,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=1)
        if tq.count_ops().get('cz')!=9: continue
        s=phys_score(tq,emb)
        if bb is None or s>bb[0]: bb=(s,dict(zip(par,cmb)),tq.count_ops().get('sx'))
    results.append((bb[0],bb[2],k,hc,path,f,bb[1],emb)); print(results[-1][:2],emb,flush=True)
results.sort(key=lambda r:-r[0])
pickle.dump(results,open('scratch/refined12.pkl','wb'))
print(results[0])
