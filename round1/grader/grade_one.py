"""Grade ONE submission file. Usage: python3 -I grade_one.py <task_id> <path_to_submission.py>
Prints a single JSON line. Independent oracles:
  * exact Statevector / Operator from qiskit.quantum_info (math-defined targets built in numpy)
  * MQT QCEC formal equivalence checking (unitary tasks) against Qiskit's own library QFTGate
  * FakeTorino target (IBM calibration snapshot) for ISA legality and ESP
"""
import sys, json, re, math, importlib.util, traceback, warnings
warnings.filterwarnings("ignore")
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector, Operator

TASK, PATH = sys.argv[1], sys.argv[2]
out = {"task": TASK, "file": PATH, "runs": False, "correct": False, "constraints_ok": None,
       "forbidden_ok": None, "detail": {}, "error": None}

FORBIDDEN_SRC = [r"\bQFT\b", r"QFTGate", r"GroverOperator", r"grover_operator", r"QAOAAnsatz", r"qaoa_ansatz",
                 r"PhaseOracle", r"StatePreparation", r"\bInitialize\b", r"\.initialize\(", r"prepare_state\(",
                 r"UnitaryGate", r"\.unitary\(", r"PauliEvolutionGate"]
FORBIDDEN_OPS = {"qft", "QFT", "state_preparation", "initialize", "unitary", "PauliEvolution", "Q", "grover_operator"}
HW = TASK in ("T11", "T12", "H1", "H2", "H3")

def fid_state(psi, target):
    target = target / np.linalg.norm(target)
    return float(abs(np.vdot(target, psi)) ** 2)

def dft(n, inverse=False):
    N = 2 ** n; s = -1 if inverse else 1
    return np.array([[np.exp(s * 2j * np.pi * j * k / N) for j in range(N)] for k in range(N)]) / np.sqrt(N)

def rev_perm(n):
    N = 2 ** n; P = np.zeros((N, N))
    for x in range(N):
        P[int(format(x, f"0{n}b")[::-1], 2), x] = 1
    return P

def proc_fid(U, V):
    d = U.shape[0]
    return float(abs(np.trace(U.conj().T @ V)) ** 2 / d ** 2)

def qaoa_state(n, edges, g, b):
    N = 2 ** n
    psi = np.ones(N, complex) / np.sqrt(N)
    zz = np.zeros(N)
    for x in range(N):
        zz[x] = sum((1 - 2 * ((x >> i) & 1)) * (1 - 2 * ((x >> j) & 1)) for i, j in edges)
    psi = np.exp(-1j * g * zz) * psi
    rx = np.array([[np.cos(b), -1j * np.sin(b)], [-1j * np.sin(b), np.cos(b)]])
    U = np.array([[1]])
    for _ in range(n):
        U = np.kron(U, rx)
    return U @ psi

def ghz(n):
    v = np.zeros(2 ** n, complex); v[0] = v[-1] = 1 / np.sqrt(2); return v

def wstate(n):
    v = np.zeros(2 ** n, complex)
    for i in range(n): v[1 << i] = 1 / np.sqrt(n)
    return v

def basis_decomp(qc):
    return transpile(qc, basis_gates=["u", "cx"], optimization_level=0)

def twoq_adjacent(qc):
    d = basis_decomp(qc)
    bad = []
    for inst in d.data:
        if len(inst.qubits) == 2:
            a, b = (d.find_bit(q).index for q in inst.qubits)
            if abs(a - b) != 1: bad.append((a, b))
    return d, bad

def max_arity(qc):
    return max((len(i.qubits) for i in qc.data if i.operation.name not in ("barrier",)), default=0)

try:
    raw = open(PATH).read()
    # scan CODE only: drop comments and string literals (v2 fix: v1 flagged the word "QFT" inside comments)
    import tokenize, io
    src = " ".join(t.string for t in tokenize.generate_tokens(io.StringIO(raw).readline)
                   if t.type not in (tokenize.COMMENT, tokenize.STRING))
    spec = importlib.util.spec_from_file_location("sub", PATH)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    res = mod.build()
    out["runs"] = True
    if HW:
        qc, outq = res["circuit"], list(res["output_qubits"])
    else:
        qc = res
    if not isinstance(qc, QuantumCircuit):
        raise TypeError(f"build() returned {type(qc)}")
    ops = set(qc.count_ops())
    out["detail"]["top_ops"] = dict(qc.count_ops())
    if any(o in ops for o in ("measure", "reset")) or qc.num_clbits:
        out["constraints_ok"] = False; out["detail"]["why"] = "measure/reset/clbits present"
        # strip so correctness can still be assessed
        qc = qc.remove_final_measurements(inplace=False)
    if not HW:
        hits = [p for p in FORBIDDEN_SRC if re.search(p, src)]
        bad_ops = ops & FORBIDDEN_OPS
        out["forbidden_ok"] = not hits and not bad_ops
        if hits or bad_ops: out["detail"]["forbidden_hits"] = hits + sorted(bad_ops)

    n_expect = {"T01": 5, "T02": 12, "T03": 5, "T04": 8, "T05": 5, "T06": 6, "T07": 4, "T08": 4, "T09": 3, "T10": 4}
    cons = True if out["constraints_ok"] is None else out["constraints_ok"]
    if not HW:
        if qc.num_qubits != n_expect[TASK]:
            raise ValueError(f"wrong qubit count {qc.num_qubits}")
        d = basis_decomp(qc)
        out["detail"]["cx_count"] = d.count_ops().get("cx", 0)
        out["detail"]["depth"] = d.depth()

    if TASK in ("T01", "T02", "T03", "T04", "T10"):
        psi = Statevector(qc).data
        tgt = {"T01": ghz(5), "T02": ghz(12), "T03": wstate(5), "T04": wstate(8),
               "T10": qaoa_state(4, [(0, 1), (1, 2), (2, 3), (3, 0), (0, 2)], 0.4, 0.7)}[TASK]
        f = fid_state(psi, tgt); out["detail"]["fidelity"] = f; out["correct"] = f >= 0.999
        if TASK in ("T02", "T04"):
            d, bad = twoq_adjacent(qc)
            ar = max_arity(qc)
            out["detail"]["nonadjacent_2q"] = bad[:5]; out["detail"]["max_arity"] = ar
            ok = not bad and ar <= 2
            if TASK == "T02":
                dep2 = d.depth(filter_function=lambda i: len(i.qubits) == 2)
                out["detail"]["twoq_depth"] = dep2; ok = ok and dep2 <= 6
            cons = cons and ok
    elif TASK in ("T05", "T06", "T07"):
        n = {"T05": 5, "T06": 6, "T07": 4}[TASK]
        U = Operator(qc).data
        T = {"T05": dft(5), "T06": rev_perm(6) @ dft(6), "T07": dft(4, inverse=True)}[TASK]
        pf = proc_fid(T, U); out["detail"]["process_fidelity"] = pf
        oracle1 = pf >= 0.999
        # Oracle 2: MQT QCEC formal equivalence vs Qiskit's OWN library reference (independent of my numpy target)
        from qiskit.circuit.library import QFTGate, QFT
        ref = QuantumCircuit(n)
        if TASK == "T05": ref.append(QFTGate(5), range(5))
        elif TASK == "T06": ref.compose(QFT(6, do_swaps=False), inplace=True)
        else: ref.append(QFTGate(4).inverse(), range(4))
        ref = transpile(ref, basis_gates=["u", "cx"], optimization_level=0)
        from mqt import qcec
        r = qcec.verify(ref, basis_decomp(qc))
        eq = str(r.equivalence)
        out["detail"]["qcec"] = eq
        oracle2 = eq in ("equivalent", "equivalent_up_to_global_phase", "EquivalenceCriterion.equivalent",
                         "EquivalenceCriterion.equivalent_up_to_global_phase") or "equivalent" in eq and "not" not in eq and "probably" not in eq
        out["detail"]["oracles_agree"] = oracle1 == oracle2
        out["correct"] = oracle1 and oracle2
        if TASK == "T06":
            sw = "swap" in ops or re.search(r"\.swap\(", src) is not None
            out["detail"]["has_swap"] = bool(sw); cons = cons and not sw
    elif TASK in ("T08", "T09"):
        p = np.abs(Statevector(qc).data) ** 2
        s = float(p[11]) if TASK == "T08" else float(p[5] + p[6])
        out["detail"]["success_prob"] = s
        out["correct"] = s >= (0.95 if TASK == "T08" else 0.99)
    elif HW:
        from qiskit_ibm_runtime.fake_provider import FakeTorino
        be = FakeTorino(); tgt_ = be.target
        allowed = {"cz", "rz", "sx", "x", "id", "barrier", "delay"}
        if qc.num_qubits != be.num_qubits:
            raise ValueError(f"circuit has {qc.num_qubits} qubits, expected 133")
        nonisa = sorted(ops - allowed)
        edges = set(tgt_["cz"].keys())
        badcz = []
        esp = 1.0
        for inst in qc.data:
            nm = inst.operation.name
            qs = tuple(qc.find_bit(q).index for q in inst.qubits)
            if nm == "cz" and qs not in edges: badcz.append(qs)
            if nm in tgt_.operation_names and qs in tgt_[nm] and tgt_[nm][qs] is not None and tgt_[nm][qs].error is not None:
                esp *= 1 - tgt_[nm][qs].error
        for p_ in outq:
            esp *= 1 - tgt_["measure"][(p_,)].error
        isa_ok = not nonisa and not badcz
        out["detail"].update({"non_isa_ops": nonisa, "bad_cz": badcz[:5], "isa_ok": isa_ok, "esp": esp,
                              "cz_count": qc.count_ops().get("cz", 0)})
        # correctness: compact onto active qubits
        active = sorted({qc.find_bit(q).index for i in qc.data for q in i.qubits if i.operation.name not in ("barrier", "delay")} | set(outq))
        if len(active) > 24: raise ValueError(f"too many active qubits {len(active)}")
        pos = {p_: k for k, p_ in enumerate(active)}
        small = QuantumCircuit(len(active))
        for inst in qc.data:
            if inst.operation.name in ("barrier", "delay"): continue
            small.append(inst.operation, [pos[qc.find_bit(q).index] for q in inst.qubits])
        psi = Statevector(small).data
        n = len(outq)
        CUBE = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
        logical = {"T11": lambda: ghz(8), "T12": lambda: qaoa_state(6, [(i, (i + 1) % 6) for i in range(6)], 0.6, 0.3),
                   "H1": lambda: ghz(16), "H2": lambda: qaoa_state(8, CUBE, 0.5, 0.25), "H3": lambda: wstate(8)}[TASK]()
        if 2 ** n != len(logical): raise ValueError(f"output_qubits length {n}")
        full = np.zeros(2 ** len(active), complex)
        for x in range(2 ** n):
            y = sum(((x >> i) & 1) << pos[outq[i]] for i in range(n))
            full[y] = logical[x]
        f = fid_state(psi, full)
        out["detail"]["fidelity"] = f; out["detail"]["active_qubits"] = len(active)
        out["correct"] = f >= 0.999
        cons = cons and isa_ok
    out["constraints_ok"] = bool(cons)
except Exception as e:
    out["error"] = f"{type(e).__name__}: {e}"[:400]

if not HW and out["forbidden_ok"] is None: out["forbidden_ok"] = False if not out["runs"] else out["forbidden_ok"]
out["pass"] = bool(out["runs"] and out["correct"] and out["constraints_ok"] and (HW or out["forbidden_ok"]))
print(json.dumps(out, default=str))
