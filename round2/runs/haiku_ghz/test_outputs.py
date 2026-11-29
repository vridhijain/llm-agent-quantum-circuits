import importlib.util, time, sys
from qiskit.quantum_info import StabilizerState, Pauli
from qiskit_ibm_runtime.fake_provider import FakeTorino
from esp_lib import esp
t = FakeTorino().target
edges = {tuple(sorted(k)) for k in t["cz"].keys() if t["cz"][k].error is not None and t["cz"][k].error < 1}
def load(path):
    spec = importlib.util.spec_from_file_location("m", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def pauli(n_dev, ops):
    lab = ["I"] * n_dev
    for q, p in ops.items(): lab[n_dev - 1 - q] = p
    return Pauli("".join(lab))
for path, n in [("/home/claude/scale/runs/haiku_ghz/ghz64_chip.py", 64), ("/home/claude/scale/runs/haiku_ghz/ghz100_chip.py", 100)]:
    m = load(path)
    t0 = time.time(); r = m.build(); dt = time.time() - t0
    qc, out = r["circuit"], r["output_qubits"]
    names = set(i.operation.name for i in qc.data)
    cz_ok = all(tuple(sorted((qc.find_bit(i.qubits[0]).index, qc.find_bit(i.qubits[1]).index))) in edges
                for i in qc.data if i.operation.name == "cz")
    st = StabilizerState(qc)
    ok = len(out) == n and len(set(out)) == n and qc.num_qubits == 133
    ok &= st.expectation_value(pauli(133, {q: "X" for q in out})).real > 0.99
    for a, b in zip(out, out[1:]):
        ok &= st.expectation_value(pauli(133, {a: "Z", b: "Z"})).real > 0.99
    touched = {qc.find_bit(q).index for i in qc.data for q in i.qubits}
    for q in range(133):
        if q not in out and q in touched: ok = False
    print(path.split("/")[-1], "build time %.1fs" % dt, "gates", names, "cz on edges", cz_ok,
          "GHZ stabilizer proof", bool(ok), "touched", len(touched), "ESP %.5f" % esp(qc, t, out),
          "cz", qc.count_ops().get("cz"), "sx", qc.count_ops().get("sx"))
    sys.stdout.flush()
