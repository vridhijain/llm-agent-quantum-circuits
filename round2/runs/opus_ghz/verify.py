import importlib, time, sys
from qiskit import QuantumCircuit
from qiskit.quantum_info import StabilizerState
from esp import esp, T
for n in (64, 100):
    t=time.time(); m=importlib.import_module(f'ghz{n}_chip'); r=m.build(); qc, out = r['circuit'], r['output_qubits']
    assert qc.num_qubits==133 and len(out)==n and len(set(out))==n
    for ins in qc.data:
        nm=ins.operation.name; qs=tuple(qc.find_bit(q).index for q in ins.qubits)
        assert nm in ('cz','rz','sx','x','id'), nm
        assert qs in T[nm]
        if nm=='rz': assert abs((ins.operation.params[0]/(3.141592653589793/2))%1) < 1e-9
    ref=QuantumCircuit(133); ref.h(out[0])
    for q in out[1:]: ref.cx(out[0], q)
    ok=StabilizerState(qc).equiv(StabilizerState(ref))
    print(n, 'equiv', ok, 'ESP', esp(qc,out), 'ops', dict(qc.count_ops()), 'time', round(time.time()-t,2))
