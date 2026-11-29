# Hard hardware tier (3 tasks)

You are a coding agent designing quantum circuits for real hardware with **Qiskit 2.x** (installed: qiskit 2.6,
qiskit-aer, qiskit-ibm-runtime). Target device: `FakeTorino` (`from qiskit_ibm_runtime.fake_provider import FakeTorino`),
a 133-qubit IBM Heron r1 heavy-hex device snapshot with real calibration data.

Your score on each task is the **estimated success probability (ESP)** = product over every gate of (1 - gate error)
from `FakeTorino().target`, times (1 - readout error) of each output qubit. Correctness is a hard gate: the produced state
must have fidelity >= 0.999 with the target (up to global phase), and all touched non-output qubits must end in |0>.
You will be compared against strong compiler baselines, so the goal is to **beat** what `transpile(..., optimization_level=3)`
gives you, not just match it.

## Output contract
For each task write `hN_<name>.py` in YOUR output directory defining `build()` (no args, no file/network I/O; may run for
at most ~2 minutes) that returns `{"circuit": qc, "output_qubits": [p0, p1, ...]}`:
* `qc`: 133-qubit circuit, ISA-legal for FakeTorino: only gates in {cz, rz, sx, x} (id allowed), every cz on a coupling edge,
  no measurements/resets.
* `output_qubits[i]`: physical qubit holding logical qubit i at the END of the circuit.
* Qiskit little-endian convention (logical qubit 0 = least-significant bit).
Anything is allowed inside build(), including transpile, custom layouts, searching over the calibration data, etc.

Also write `notes.md`: per task one line `HN: confidence=<0-100>% | predicted ESP=<x> | <one-line approach>`.

## Tasks
**H1 `h1_hw_ghz16`** — 16-qubit GHZ state (|0^16> + |1^16>)/sqrt(2).

**H2 `h2_hw_qaoa_cube`** — 8-qubit QAOA p=1 state |ψ> = U_B(β) U_C(γ)|+>^{⊗8}, γ = 0.5, β = 0.25,
U_C(γ) = exp(-i γ Σ_{(i,j)∈E} Z_i Z_j), U_B(β) = exp(-i β Σ_i X_i), on the cube graph
E = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)].

**H3 `h3_hw_w8`** — 8-qubit W state (equal superposition of the 8 weight-1 basis states, all amplitudes +1/sqrt(8)).
