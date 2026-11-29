import math
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit import QuantumCircuit, transpile
T = FakeTorino().target
def esp(qc, outq):
    p = 1.0
    for ins in qc.data:
        n = ins.operation.name
        if n in ('barrier',): continue
        qs = tuple(qc.find_bit(q).index for q in ins.qubits)
        e = T[n][qs].error or 0.0
        p *= (1 - e)
    for q in outq: p *= (1 - T['measure'][(q,)].error)
    return p
def baseline(n, seeds=20):
    qc = QuantumCircuit(n); qc.h(0)
    for i in range(n-1): qc.cx(i, i+1)
    best = 0
    for s in range(seeds):
        tq = transpile(qc, FakeTorino(), optimization_level=3, seed_transpiler=s)
        outq = tq.layout.final_index_layout()
        best = max(best, esp(tq, outq))
    return best
if __name__ == '__main__':
    import sys
    for n in (64, 100): print(n, baseline(n))
