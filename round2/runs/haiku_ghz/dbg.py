from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
backend = FakeTorino(); t = backend.target
n=100
qc = QuantumCircuit(n); qc.h(0)
for i in range(n-1): qc.cx(i, i+1)
tc = transpile(qc, backend, optimization_level=3, seed_transpiler=0)
bad=[]
for inst in tc.data:
    name=inst.operation.name
    if name in ("barrier","delay"): continue
    q=tuple(tc.find_bit(x).index for x in inst.qubits)
    e=t[name][q].error
    if e is None or e>=0.5: bad.append((name,q,e))
print("bad gates", bad[:5], len(bad))
out=tc.layout.final_index_layout()
print([ (q, t['measure'][(q,)].error) for q in out if (t['measure'][(q,)].error or 0)>=0.5][:5])
print(len(out), out[:10])
