from qiskit_ibm_runtime.fake_provider import FakeTorino
b = FakeTorino()
t = b.target
print("n", t.num_qubits, sorted(t.operation_names))
for name in ["cz","sx","x","rz","id","measure"]:
    if name in t:
        d = t[name]
        errs = [v.error for v in d.values() if v is not None and v.error is not None]
        print(name, len(d), "min", min(errs) if errs else None, "max", max(errs) if errs else None, "n_err", len(errs))
    else:
        print(name, "absent")
print("rz sample", [ (q, t['rz'][(q,)].error) for q in range(3)] if 'rz' in t else None)
print("cz sample", list(t['cz'].items())[:2])
