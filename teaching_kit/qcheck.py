"""qcheck: verify AI-written quantum circuits, from textbook correctness to chip-readiness.

Every check here is independent of the AI that wrote the circuit:
  * exact statevector / unitary comparison against the MATH definition (small circuits)
  * MQT QCEC formal equivalence proof against Qiskit's own reference (unitaries)
  * stabilizer proof for Clifford states such as GHZ (works at 100+ qubits)
  * IBM chip rules (native gates, wired pairs) and ESP from real calibration data (FakeTorino)
  * optional noisy simulation (Aer + FakeTorino noise model) as a second opinion on ESP
"""
import warnings
warnings.filterwarnings("ignore")
import numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector, Operator, StabilizerState, Pauli

NATIVE = {"cz", "rz", "sx", "x", "id", "barrier", "delay"}


# ---------- targets built from the math, not from another program ----------
def ghz_vector(n):
    v = np.zeros(2 ** n, complex); v[0] = v[-1] = 1 / np.sqrt(2); return v

def w_vector(n):
    v = np.zeros(2 ** n, complex)
    for i in range(n): v[1 << i] = 1 / np.sqrt(n)
    return v

def dft_matrix(n, inverse=False):
    """F|j> = 1/sqrt(N) sum_k exp(+2 pi i jk/N)|k>, Qiskit little-endian (qubit 0 = least significant bit)."""
    N = 2 ** n; s = -1 if inverse else 1
    j, k = np.meshgrid(np.arange(N), np.arange(N))
    return np.exp(s * 2j * np.pi * j * k / N) / np.sqrt(N)

def qaoa_vector(n, edges, gamma, beta):
    """U_B(beta) U_C(gamma)|+>^n with U_C = exp(-i gamma sum ZZ), U_B = exp(-i beta sum X).
    Applies RX one qubit at a time (memory ~ 2^n, fine up to ~26 qubits)."""
    N = 2 ** n; x = np.arange(N)
    zz = np.zeros(N)
    for i, j in edges:
        zz += (1 - 2 * ((x >> i) & 1)) * (1 - 2 * ((x >> j) & 1))
    psi = (np.exp(-1j * gamma * zz) / np.sqrt(N)).reshape([2] * n)
    rx = np.array([[np.cos(beta), -1j * np.sin(beta)], [-1j * np.sin(beta), np.cos(beta)]])
    for q in range(n):  # little-endian: qubit q is axis n-1-q
        psi = np.moveaxis(np.tensordot(rx, psi, axes=([1], [n - 1 - q])), 0, n - 1 - q)
    return psi.reshape(-1)


# ---------- correctness ----------
def state_fidelity(qc, target):
    """|<target|psi>|^2, ignores global phase. Exact; practical up to ~25 qubits."""
    psi = Statevector(qc).data
    return float(abs(np.vdot(target / np.linalg.norm(target), psi)) ** 2)

def unitary_fidelity(qc, U_target):
    """Process fidelity |Tr(U_t^dag U)|^2 / d^2, ignores global phase."""
    U = Operator(qc).data; d = U.shape[0]
    return float(abs(np.trace(U_target.conj().T @ U)) ** 2 / d ** 2)

def qcec_proof(qc, reference):
    """Formal equivalence check with MQT QCEC. Returns e.g. 'equivalent' / 'not_equivalent'."""
    from mqt import qcec
    a = transpile(reference, basis_gates=["u", "cx"], optimization_level=0)
    b = transpile(qc, basis_gates=["u", "cx"], optimization_level=0)
    return str(qcec.verify(a, b).equivalence).split(".")[-1]


# ---------- hardware (IBM Torino snapshot) ----------
def backend():
    from qiskit_ibm_runtime.fake_provider import FakeTorino
    return FakeTorino()

def chip_rules(qc, be):
    """List of violations: non-native gates, and CZs on qubit pairs that are not wired together."""
    problems = []
    bad = sorted(set(qc.count_ops()) - NATIVE)
    if bad: problems.append(f"non-native gates: {bad}")
    if qc.num_qubits != be.num_qubits: problems.append(f"circuit has {qc.num_qubits} qubits, chip has {be.num_qubits}")
    wired = set(be.target["cz"].keys())
    off = [tuple(qc.find_bit(q).index for q in i.qubits) for i in qc.data if i.operation.name == "cz"]
    off = [p for p in off if p not in wired]
    if off: problems.append(f"{len(off)} CZ(s) on unwired pairs, e.g. {off[:3]}")
    return problems

def esp(qc, output_qubits, be):
    """Estimated success probability = prod(1 - gate error) * prod(1 - readout error of output qubits)."""
    T = be.target; e = 1.0
    for i in qc.data:
        nm = i.operation.name; qs = tuple(qc.find_bit(q).index for q in i.qubits)
        if nm in T.operation_names and qs in T[nm] and T[nm][qs] is not None and T[nm][qs].error is not None:
            e *= 1 - T[nm][qs].error
    for p in output_qubits: e *= 1 - T["measure"][(p,)].error
    return e

def touched_qubits(qc):
    return sorted({qc.find_bit(q).index for i in qc.data if i.operation.name not in ("barrier", "delay") for q in i.qubits})

def ghz_proof_stabilizer(qc, output_qubits):
    """Exact proof that output qubits hold GHZ and every other touched qubit is |0>, at ANY size.
    Uses stabilizers: <X..X> = +1, <Z_i Z_i+1> = +1, <Z_j> = +1 on helpers. Needs a Clifford circuit."""
    try:
        st = StabilizerState(qc)
    except Exception as e:
        return False, f"not a Clifford circuit, stabilizer proof unavailable ({type(e).__name__})"
    n = qc.num_qubits
    def P(ops):
        l = ["I"] * n
        for q, o in ops: l[q] = o
        return Pauli("".join(l[::-1]))
    checks = [P([(q, "X") for q in output_qubits])]
    checks += [P([(output_qubits[i], "Z"), (output_qubits[i + 1], "Z")]) for i in range(len(output_qubits) - 1)]
    checks += [P([(q, "Z")]) for q in touched_qubits(qc) if q not in output_qubits]
    vals = [st.expectation_value(c) for c in checks]
    ok = all(abs(v - 1) < 1e-9 for v in vals)
    return ok, f"{len(checks)} stabilizers checked on {len(output_qubits)}-qubit GHZ" + ("" if ok else f", {sum(abs(v-1)>1e-9 for v in vals)} failed")

def chip_state_fidelity(qc, output_qubits, logical_target):
    """Exact fidelity for small chip circuits: simulate only the touched qubits (others stay |0>)."""
    act = sorted(set(touched_qubits(qc)) | set(output_qubits))
    if len(act) > 24: raise ValueError(f"{len(act)} touched qubits: too many for exact simulation")
    pos = {p: k for k, p in enumerate(act)}
    small = QuantumCircuit(len(act))
    for i in qc.data:
        if i.operation.name in ("barrier", "delay"): continue
        small.append(i.operation, [pos[qc.find_bit(q).index] for q in i.qubits])
    psi = Statevector(small).data; n = len(output_qubits)
    full = np.zeros(2 ** len(act), complex)
    for x in range(2 ** n):
        full[sum(((x >> i) & 1) << pos[output_qubits[i]] for i in range(n))] = logical_target[x]
    return float(abs(np.vdot(full, psi)) ** 2)

def compiler_baseline(logical_qc, be, seeds=20):
    """What IBM's compiler does with the textbook circuit: transpile at O3, best ESP over `seeds` tries."""
    best = None
    for s in range(seeds):
        t = transpile(logical_qc, be, optimization_level=3, seed_transpiler=s)
        oq = list(t.layout.final_index_layout()); e = esp(t, oq, be)
        if best is None or e > best[0]: best = (e, t, oq)
    return best

def noisy_ghz_hellinger(qc, output_qubits, be, shots=4000, seed=7):
    """Second opinion: run with the chip's noise model and compare to the ideal 50/50 of 0..0 and 1..1."""
    from qiskit import ClassicalRegister
    from qiskit_aer import AerSimulator
    from qiskit_aer.noise import NoiseModel
    from qiskit.quantum_info import hellinger_fidelity
    m = qc.copy(); n = len(output_qubits); cr = ClassicalRegister(n); m.add_register(cr)
    for i, p in enumerate(output_qubits): m.measure(p, cr[i])
    sim = AerSimulator(noise_model=NoiseModel.from_backend(be), method="matrix_product_state")
    c = sim.run(m, shots=shots, seed_simulator=seed).result().get_counts()
    return hellinger_fidelity(c, {"0" * n: 0.5, "1" * n: 0.5})


# ---------- a simple "expert" baseline: pick low-error qubits, then fan GHZ out along them ----------
def calibration_aware_ghz(n, be, starts=None):
    """Grow a low-error connected tree of n qubits (Prim-style, cost = -log fidelity of CZ + readout + sx),
    then build GHZ as H on the root and CNOTs (H-CZ-H) along the tree. Returns (circuit, output_qubits)."""
    import math
    T = be.target; w = {}; adj = {}
    for (a, b), p in T["cz"].items():
        e = p.error if p is not None and p.error is not None else 1.0
        k = (min(a, b), max(a, b)); w[k] = min(w.get(k, 9.0), -math.log(max(1e-9, 1 - e)))
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    node = {q: -math.log(max(1e-9, 1 - T["measure"][(q,)].error)) - 2 * math.log(max(1e-9, 1 - (T["sx"][(q,)].error or 0))) for q in adj}
    best = None
    for s in (starts or sorted(adj)):
        inn, edges, cost = [s], [], node[s]
        while len(inn) < n:
            cand = [(w[(min(a, b), max(a, b))] + node[b], a, b) for a in inn for b in adj[a] if b not in inn]
            if not cand: break
            c, a, b = min(cand); inn.append(b); edges.append((a, b)); cost += c
        if len(inn) == n and (best is None or cost < best[0]): best = (cost, inn, edges)
    _, nodes, edges = best
    L = QuantumCircuit(be.num_qubits); L.h(nodes[0])
    for a, b in edges: L.cx(a, b)
    t = transpile(L, be, optimization_level=3, initial_layout=list(range(be.num_qubits)), routing_method="none", seed_transpiler=0)
    oq = [t.layout.final_index_layout()[q] for q in nodes]
    return t, oq
