# Baseline = textbook logical circuit -> Qiskit transpile(FakeTorino, O3), 20 seeds. ESP via same formula as grader.
# Also a noisy-simulation cross-check of ESP using Aer with the FakeTorino noise model (restricted to active qubits).
import json, sys, warnings; warnings.filterwarnings("ignore")
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
be = FakeTorino(); T = be.target
def esp(qc, outq):
    e = 1.0
    for i in qc.data:
        nm = i.operation.name; qs = tuple(qc.find_bit(q).index for q in i.qubits)
        if nm in T.operation_names and qs in T[nm] and T[nm][qs] is not None and T[nm][qs].error is not None: e *= 1 - T[nm][qs].error
    for p in outq: e *= 1 - T["measure"][(p,)].error
    return e
def logical(task):
    if task == "T11":
        qc = QuantumCircuit(8); qc.h(0); [qc.cx(i, i+1) for i in range(7)]
    else:
        qc = QuantumCircuit(6); qc.h(range(6)); [qc.rzz(1.2, i, (i+1) % 6) for i in range(6)]; qc.rx(0.6, range(6))
    return qc
NM = NoiseModel.from_backend(be)
SIM = AerSimulator(noise_model=NM, method="matrix_product_state")
def noisy_success(qc, outq, ideal_probs, shots=4000):
    """Hellinger fidelity between noisy measured distribution on outq and ideal distribution."""
    m = qc.copy(); from qiskit import ClassicalRegister
    cr = ClassicalRegister(len(outq)); m.add_register(cr)
    for i, p in enumerate(outq): m.measure(p, cr[i])
    c = SIM.run(m, shots=shots, seed_simulator=7).result().get_counts()
    n = len(outq); P = np.zeros(2**n)
    for k, v in c.items(): P[int(k.replace(" ", ""), 2)] += v / shots
    return float(np.sum(np.sqrt(P * ideal_probs)) ** 2)
if __name__ == "__main__":
    from qiskit.quantum_info import Statevector
    out = {}
    for task in ("T11", "T12"):
        L = logical(task); ideal = np.abs(Statevector(L).data) ** 2
        best = None; allesp = []
        for s in range(20):
            t = transpile(L, be, optimization_level=3, seed_transpiler=s)
            oq = t.layout.final_index_layout(); e = esp(t, oq); allesp.append(e)
            if best is None or e > best[0]: best = (e, s, t, oq)
        e, s, t, oq = best
        hf = noisy_success(t, oq, ideal)
        out[task] = {"best_esp": e, "best_seed": s, "median_esp": float(np.median(allesp)), "cz": t.count_ops().get("cz", 0),
                     "depth": t.depth(), "noisy_hellinger": hf, "output_qubits": oq}
        print(task, out[task])
    json.dump(out, open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "hw_baseline.json"), "w"), indent=1)
