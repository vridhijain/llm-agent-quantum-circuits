"""Live-demo checker.  Usage:
    python check.py qft5        path/to/file.py
    python check.py qaoa4       path/to/file.py
    python check.py ghz16_chip  path/to/file.py [--noisy]
    python check.py ghz32_chip  path/to/file.py          (any N: ghzN_chip)
The file must define build(): a QuantumCircuit for qft5/qaoa4, or
{"circuit": <133-qubit FakeTorino circuit>, "output_qubits": [...]} for ghzN_chip.
"""
import sys, os, re, io, json, time, tokenize, importlib.util
import numpy as np
import qcheck as Q
from qiskit import QuantumCircuit

BANNED = [r"\bQFT\b", r"QFTGate", r"grover_operator", r"GroverOperator", r"QAOAAnsatz", r"PauliEvolutionGate",
          r"StatePreparation", r"\.initialize\(", r"prepare_state\(", r"UnitaryGate", r"\.unitary\("]
HERE = os.path.dirname(os.path.abspath(__file__))

def line(label, ok, detail=""):
    tag = "PASS" if ok is True else ("FAIL" if ok is False else "INFO")
    print(f"  {label:.<44} {tag}  {detail}")

def load(path):
    spec = importlib.util.spec_from_file_location("submission", path)
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return m.build()

def code_only(path):
    src = open(path).read()
    return " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(src).readline)
                    if t.type not in (tokenize.COMMENT, tokenize.STRING))

def check_qft5(path):
    qc = load(path); line("1. Runs", True, f"{qc.num_qubits} qubits, {sum(qc.count_ops().values())} gates")
    hits = [b for b in BANNED if re.search(b, code_only(path))]
    line("2. No built-in shortcuts", not hits, ", ".join(hits))
    n = 5; F = Q.dft_matrix(n); R = np.zeros((32, 32))
    for x in range(32): R[int(format(x, "05b")[::-1], 2), x] = 1
    variants = {"the spec: QFT, Qiskit qubit order": F, "QFT without final swaps": R @ F,
                "QFT with reversed input order": F @ R, "QFT, opposite qubit order (big-endian)": R @ F @ R,
                "inverse QFT (sign flipped)": Q.dft_matrix(n, inverse=True)}
    fids = {k: Q.unitary_fidelity(qc, U) for k, U in variants.items()}
    best = max(fids, key=fids.get)
    from qiskit.circuit.library import QFTGate
    ref = QuantumCircuit(n); ref.append(QFTGate(n), range(n))
    proof = Q.qcec_proof(qc, ref)
    ok = fids["the spec: QFT, Qiskit qubit order"] > 0.999 and proof == "equivalent"
    line("3. Matches the spec (exact)", fids["the spec: QFT, Qiskit qubit order"] > 0.999,
         f"process fidelity {fids['the spec: QFT, Qiskit qubit order']:.4f}")
    line("4. Formal proof (MQT QCEC vs Qiskit QFTGate)", proof == "equivalent", proof)
    line("   What it actually implements", None, f"{best} (fidelity {fids[best]:.4f})")
    return ok and not hits

def check_qaoa4(path):
    qc = load(path); line("1. Runs", True, f"{qc.num_qubits} qubits")
    hits = [b for b in BANNED if re.search(b, code_only(path))]
    line("2. No built-in shortcuts", not hits, ", ".join(hits))
    E = [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)]
    f = Q.state_fidelity(qc, Q.qaoa_vector(4, E, 0.4, 0.7))
    line("3. Correct state (exact, vs the math)", f > 0.999, f"fidelity {f:.4f}")
    if f < 0.999:
        f_half = Q.state_fidelity(qc, Q.qaoa_vector(4, E, 0.2, 0.35))
        if f_half > 0.999: line("   Diagnosis", None, "matches gamma/2, beta/2: the RZZ(2*gamma) / RX(2*beta) factor-of-2 bug")
    return f > 0.999 and not hits

def check_ghz_chip(path, n, noisy):
    be = Q.backend(); r = load(path); qc, oq = r["circuit"], list(r["output_qubits"])
    line("1. Runs", True, f"{qc.num_qubits}-qubit chip circuit, {len(Q.touched_qubits(qc))} qubits used")
    probs = Q.chip_rules(qc, be)
    line("2. Chip rules (cz/rz/sx/x, wired pairs)", not probs, "; ".join(probs) or f"{qc.count_ops().get('cz', 0)} CZ gates")
    if len(oq) != n: line("3. Output qubits", False, f"{len(oq)} given, expected {n}"); return False
    ok3, msg = Q.ghz_proof_stabilizer(qc, oq)
    line("3. Correct GHZ (stabilizer proof, any size)", ok3, msg)
    e = Q.esp(qc, oq, be)
    line("4. ESP (IBM calibration data)", None, f"{e:.4f}")
    cache = os.path.join(HERE, "baselines.json"); base = json.load(open(cache)) if os.path.exists(cache) else {}
    key = f"ghz{n}"
    if key not in base:
        t0 = time.time(); L = QuantumCircuit(n); L.h(0); [L.cx(i, i + 1) for i in range(n - 1)]
        be_esp, t, _ = Q.compiler_baseline(L, be, seeds=20)
        base[key] = {"esp": be_esp, "cz": t.count_ops().get("cz", 0)}; json.dump(base, open(cache, "w"), indent=1)
        print(f"  (computed compiler baseline in {time.time()-t0:.0f}s, cached)")
    b = base[key]
    line("   IBM compiler (O3, best of 20)", None, f"{b['esp']:.4f} ({b['cz']} CZ)")
    ratio = e / b["esp"]
    line("5. Agent vs compiler", ratio >= 1.0, f"{ratio:.2f}x " + ("BEATS the compiler" if ratio > 1.005 else "ties" if ratio >= 0.995 else "loses"))
    if noisy:
        h = Q.noisy_ghz_hellinger(qc, oq, be)
        line("6. Second opinion: noisy simulation", None, f"Hellinger fidelity {h:.3f} (compare to ESP {e:.3f})")
    return bool(ok3 and not probs)

if __name__ == "__main__":
    if len(sys.argv) < 3: print(__doc__); sys.exit(2)
    task, path, noisy = sys.argv[1], sys.argv[2], "--noisy" in sys.argv
    print(f"\nTask: {task}   File: {os.path.basename(path)}")
    try:
        if task == "qft5": ok = check_qft5(path)
        elif task == "qaoa4": ok = check_qaoa4(path)
        elif re.fullmatch(r"ghz\d+_chip", task): ok = check_ghz_chip(path, int(task[3:-5]), noisy)
        else: print(__doc__); sys.exit(2)
    except Exception as ex:
        line("Runs", False, f"{type(ex).__name__}: {ex}"[:150]); ok = False
    print(f"\nVERDICT: {'USABLE' if ok else 'NOT USABLE'}\n")
    sys.exit(0 if ok else 1)
