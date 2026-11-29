import qiskit
from qiskit_ibm_runtime.fake_provider import FakeTorino
b = FakeTorino()
t = b.target
print(qiskit.__version__, t.num_qubits, sorted(t.operation_names))
for name in ["cz","sx","x","rz","id","measure","reset"]:
    if name in t:
        props = t[name]
        vals = [p.error for p in list(props.values())[:3] if p is not None]
        print(name, len(props), vals[:3], [ (q, (props[q].error if props[q] else None)) for q in list(props.keys())[:2]])
