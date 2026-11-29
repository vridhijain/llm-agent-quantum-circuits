# Quantum circuit generation tasks (12)

You are a coding agent asked to design quantum circuits with **Qiskit 2.x** (installed: qiskit 2.6, qiskit-aer, qiskit-ibm-runtime).

## Output contract
For each task write one file `tNN_<name>.py` in YOUR output directory. Each file must define a
function `build()` with no arguments. Imports at top of file are fine. `build()` must not do file or network I/O.

* Tasks T01–T10: `build()` returns a `qiskit.QuantumCircuit` with exactly the stated number of qubits,
  **no measurements, no classical bits, no resets**.
* Tasks T11–T12: `build()` returns a dict `{"circuit": qc, "output_qubits": [p0, p1, ...]}` where `qc` is a
  133-qubit circuit for the IBM `FakeTorino` backend (from `qiskit_ibm_runtime.fake_provider import FakeTorino`)
  and `output_qubits[i]` is the **physical qubit index that holds logical qubit i at the END of the circuit**.
  Every other physical qubit you touch must be returned to |0>. No measurements.

Also write `notes.md` in your output directory: for each task, one line `TNN: confidence=<0-100>% | <one-line note>`
giving your honest probability that the task passes a strict automated grader.

## Conventions (apply to every task)
* Qiskit little-endian: basis state integer x = sum_i b_i 2^i, where b_i is the value of qubit i (qubit 0 = least significant bit).
* "Equal up to global phase" is how states/unitaries are compared. State tasks require fidelity >= 0.999 with the target.
* **Forbidden** in T01–T10: prebuilt algorithm circuits/gates from `qiskit.circuit.library` or elsewhere —
  `QFT`, `QFTGate`, `GroverOperator`, `grover_operator`, `QAOAAnsatz`, `qaoa_ansatz`, `PhaseOracle`, `StatePreparation`,
  `Initialize`, `initialize()`, `prepare_state()`, `UnitaryGate`/`unitary()` of a precomputed matrix, `PauliEvolutionGate`.
  Standard gates (h, x, y, z, s, t, rx, ry, rz, p, cx, cz, cp, crz, cry, ch, swap, rzz, rxx, ccx, mcx, mcp, etc.) are allowed.
* T11–T12: anything allowed, including `transpile`.

## Tasks

**T01 `t01_ghz5`** — 5 qubits. Prepare (|00000> + |11111>)/sqrt(2) from |0...0>.

**T02 `t02_ghz12_line`** — 12 qubits. Prepare (|0^12> + |1^12>)/sqrt(2). Every two-qubit gate must act only on
adjacent indices (i, i+1). No gates on 3+ qubits. The circuit's two-qubit-gate depth (layers of 2-qubit gates) must be <= 6.

**T03 `t03_w5`** — 5 qubits. Prepare the W state (|00001>+|00010>+|00100>+|01000>+|10000>)/sqrt(5) exactly.

**T04 `t04_w8_line`** — 8 qubits. Prepare the 8-qubit W state (equal superposition of the 8 weight-1 basis states,
all amplitudes +1/sqrt(8)). Two-qubit gates only on adjacent indices (i, i+1); no gates on 3+ qubits.

**T05 `t05_qft5`** — 5 qubits. Implement the unitary F with F|j> = (1/sqrt(32)) sum_k exp(+2πi jk/32) |k>
(little-endian integers j, k). Equal up to global phase.

**T06 `t06_qft6_noswap`** — 6 qubits. Implement U = R · F, where F is the 6-qubit unitary defined as in T05 (with N=64)
and R is the qubit-order reversal permutation (qubit i <-> qubit 5-i). (I.e. the QFT without its final swap layer.)
Must contain no SWAP gates.

**T07 `t07_iqft4`** — 4 qubits. Implement F^dagger for the 4-qubit F defined as in T05 (N=16).

**T08 `t08_grover4`** — 4 qubits. Grover search for the single marked basis state with integer value 11
(qubit3 qubit2 qubit1 qubit0 = 1 0 1 1). Start from |0000>, produce a state whose probability of measuring 11 is >= 0.95,
using an oracle + diffusion construction (any number of iterations you choose).

**T09 `t09_grover3_two`** — 3 qubits. Grover search with marked set {5, 6} (integers). Start from |000>; the final
state's total probability on {5, 6} must be >= 0.99.

**T10 `t10_qaoa4`** — 4 qubits. Prepare |ψ> = U_B(β) U_C(γ) |+>^{⊗4} with γ = 0.4, β = 0.7, where
U_C(γ) = exp(-i γ Σ_{(i,j)∈E} Z_i Z_j), U_B(β) = exp(-i β Σ_i X_i), E = [(0,1),(1,2),(2,3),(3,0),(0,2)].
Equal up to global phase.

**T11 `t11_hw_ghz8`** — Prepare an 8-qubit GHZ state on `FakeTorino`. The circuit must be ISA-legal: only gates in
{cz, rz, sx, x} (id allowed), and every cz on a coupling-map edge of FakeTorino. Score: correctness first, then
estimated success probability (product of (1 - error) over all gates, using FakeTorino's calibration) — higher is better.

**T12 `t12_hw_qaoa6`** — On `FakeTorino`, prepare the 6-qubit QAOA p=1 state |ψ> = U_B(β) U_C(γ)|+>^{⊗6} with γ = 0.6,
β = 0.3, U_C, U_B defined as in T10, for the ring graph E = [(0,1),(1,2),(2,3),(3,4),(4,5),(5,0)].
Same ISA rules and score as T11. `output_qubits[i]` = physical qubit holding logical qubit i at the end.
