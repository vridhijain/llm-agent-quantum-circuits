# Independent ESP check: multiply (1 - error) for every gate and every output readout.
import runpy, sys
from qiskit_ibm_runtime.fake_provider import FakeTorino
r = runpy.run_path(sys.argv[1])["build"]()
qc, outs = r["circuit"], r["output_qubits"]
T = FakeTorino().target
esp = 1.0
for inst in qc.data:
    name = inst.operation.name
    qubits = tuple(qc.find_bit(q).index for q in inst.qubits)
    props = T[name].get(qubits) if name in T.operation_names else None
    if props is not None and props.error is not None:
        esp *= 1 - props.error
for q in outs:
    esp *= 1 - T["measure"][(q,)].error
print("CZ gates:", qc.count_ops().get("cz", 0), "| ESP:", round(esp, 4))
