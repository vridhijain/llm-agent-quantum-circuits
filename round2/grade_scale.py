"""Grade the scaling round. Usage: python3 grade_scale.py <run_dir> ... [--noisy]
Exact checks + ESP by default (seconds). --noisy adds Aer noisy simulations (slow: minutes, >15 min for QAOA-20 on 2 cores)."""
import sys, os, json, glob, importlib.util, time, warnings; warnings.filterwarnings("ignore")
import numpy as np
import qcheck as Q
from qiskit import QuantumCircuit, ClassicalRegister
HERE = os.path.dirname(os.path.abspath(__file__))
be = Q.backend()
G = json.load(open(os.path.join(HERE, "spec/qaoa_graphs.json"))); GAM, BET = G["gamma"], G["beta"]
BASE = os.path.join(HERE, "baselines_scale.json")
base = json.load(open(BASE)) if os.path.exists(BASE) else {}

def logical(task):
    if task.startswith("ghz"):
        n = int(task[3:]); L = QuantumCircuit(n); L.h(0); [L.cx(i, i + 1) for i in range(n - 1)]; return L
    n = int(task[4:]); E = G["graphs"][str(n)]; L = QuantumCircuit(n); L.h(range(n))
    for i, j in E: L.rzz(2 * GAM, i, j)
    L.rx(2 * BET, range(n)); return L

def baseline(task):
    if task not in base:
        t0 = time.time(); e, t, oq = Q.compiler_baseline(logical(task), be, seeds=20)
        dead = sum(1 for i in t.data if i.operation.name in be.target.operation_names and tuple(t.find_bit(q).index for q in i.qubits) in be.target[i.operation.name] and (be.target[i.operation.name][tuple(t.find_bit(q).index for q in i.qubits)] or 0) and be.target[i.operation.name][tuple(t.find_bit(q).index for q in i.qubits)].error is not None and be.target[i.operation.name][tuple(t.find_bit(q).index for q in i.qubits)].error >= 0.999)
        rec = {"esp": e, "cz": t.count_ops().get("cz", 0), "dead_gates_in_best": dead, "secs": round(time.time() - t0, 1)}
        if task.startswith("ghz"):
            th, oqh = Q.calibration_aware_ghz(int(task[3:]), be); rec["heuristic_esp"] = Q.esp(th, oqh, be)
        base[task] = rec; json.dump(base, open(BASE, "w"), indent=1)
    return base[task]

def qaoa_retained(qc, oq, n):
    """(noisy <cut> - random) / (ideal <cut> - random), Aer MPS with FakeTorino noise, 4000 shots."""
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel
    E = G["graphs"][str(n)]
    psi = Q.qaoa_vector(n, E, GAM, BET); p = np.abs(psi) ** 2
    cut = lambda x: sum(((x >> i) & 1) != ((x >> j) & 1) for i, j in E)
    ideal = float(sum(p[x] * cut(x) for x in range(2 ** n)))
    m = qc.copy(); cr = ClassicalRegister(n); m.add_register(cr)
    for i, q in enumerate(oq): m.measure(q, cr[i])
    c = AerSimulator(noise_model=NoiseModel.from_backend(be), method="matrix_product_state").run(m, shots=4000, seed_simulator=7).result().get_counts()
    noisy = sum(v * cut(int(k, 2)) for k, v in c.items()) / 4000; rnd = len(E) / 2
    return (noisy - rnd) / (ideal - rnd), ideal, noisy

def grade_file(path, noisy=True):
    task = os.path.basename(path).replace("_chip.py", "")
    out = {"task": task, "file": path, "pass": False}
    try:
        spec = importlib.util.spec_from_file_location("s", path); m = importlib.util.module_from_spec(spec)
        t0 = time.time(); spec.loader.exec_module(m); r = m.build(); out["build_secs"] = round(time.time() - t0, 1)
        qc, oq = r["circuit"], list(r["output_qubits"]); n = int(task[3:]) if task.startswith("ghz") else int(task[4:])
        out["chip_problems"] = Q.chip_rules(qc, be); out["cz"] = qc.count_ops().get("cz", 0)
        out["touched"] = len(Q.touched_qubits(qc))
        if len(oq) != n: raise ValueError(f"{len(oq)} output qubits, expected {n}")
        if task.startswith("ghz"):
            ok, msg = Q.ghz_proof_stabilizer(qc, oq); out["correct"] = ok; out["proof"] = msg
        else:
            if out["touched"] > 24: raise ValueError(f"touches {out['touched']} qubits > 24 allowed")
            f = Q.chip_state_fidelity(qc, oq, Q.qaoa_vector(n, G["graphs"][str(n)], GAM, BET)); out["fidelity"] = f; out["correct"] = f >= 0.999
        out["esp"] = Q.esp(qc, oq, be); b = baseline(task)
        bc = max(b["esp"], b.get("esp_avoid_broken", 0)); out["compiler_best"] = bc
        out["vs_compiler"] = out["esp"] / bc if bc > 0 else None
        if "heuristic_esp" in b: out["vs_heuristic"] = out["esp"] / b["heuristic_esp"]
        out["pass"] = bool(out["correct"] and not out["chip_problems"])
        if noisy and out["pass"]:
            if task.startswith("ghz"):
                if n <= 64: out["noisy_hellinger"] = Q.noisy_ghz_hellinger(qc, oq, be)
            else: out["retained"], out["ideal_cut"], out["noisy_cut"] = qaoa_retained(qc, oq, n)
    except Exception as e:
        out["error"] = f"{type(e).__name__}: {e}"[:300]
    return out

if __name__ == "__main__":
    noisy = "--noisy" in sys.argv
    for d in [a for a in sys.argv[1:] if a != "--noisy"]:
        rows = [grade_file(f, noisy=noisy) for f in sorted(glob.glob(os.path.join(d, "*_chip.py")))]
        json.dump(rows, open(os.path.join(d, "grades.json"), "w"), indent=1, default=str)
        for r in rows:
            print(os.path.basename(d), r["task"], "PASS" if r["pass"] else "FAIL", r.get("error", ""),
                  {k: (round(v, 4) if isinstance(v, float) else v) for k, v in r.items() if k in ("cz", "touched", "esp", "vs_compiler", "vs_heuristic", "fidelity", "noisy_hellinger", "retained", "build_secs")})
