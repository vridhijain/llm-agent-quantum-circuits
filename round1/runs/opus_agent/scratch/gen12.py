import pickle
exec(open('scratch/t12_refine.py').read().split('seenk=set()')[0])
r=pickle.load(open('scratch/refined12.pkl','rb'))[0]
sc,nsx,k,hc,path,f,choice,emb=r
par,occ,fwd,frames=build2(hc,path,f,None)
L=make(fwd,frames,choice)
tq=transpile(L,basis_gates=['cz','rz','sx','x'],optimization_level=3,seed_transpiler=1)
print(tq.count_ops(), phys_score(tq,emb), tq.layout)
ops=[]
for inst in tq.data:
    qs=tuple(emb[tq.find_bit(x).index] for x in inst.qubits)
    ops.append((inst.operation.name, [float(p) for p in inst.operation.params], qs))
out=[emb[hc[i]] for i in range(6)]
src='''from qiskit import QuantumCircuit

# 6-qubit ring QAOA (p=1, gamma=0.6, beta=0.3) on FakeTorino.
# Construction: CNOT+RZ phase-polynomial (parity network) on a 6-qubit physical line
# %s, using only 9 CZ (found by exhaustive BFS: <=8 CNOTs impossible on line/T shapes).
# Exploits that any CNOT network leaves |+>^6 invariant, so the initial parity frame is free.
# Single-qubit gates were then optimised to the {rz, sx} basis; gate list is hard-coded below.
OPS = %r
OUTPUT_QUBITS = %r


def build():
    qc = QuantumCircuit(133)
    for name, params, qs in OPS:
        getattr(qc, name)(*params, *qs)
    return {"circuit": qc, "output_qubits": list(OUTPUT_QUBITS)}
''' % (emb, ops, out)
open('t12_hw_qaoa6.py','w').write(src)
