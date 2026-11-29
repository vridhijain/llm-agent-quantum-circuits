# Scaling tier B: QAOA MaxCut on the chip (2 tasks)

You are a coding agent designing quantum circuits for real hardware with Qiskit 2.x (installed: qiskit 2.6,
qiskit-aer, qiskit-ibm-runtime). Target device: FakeTorino (`from qiskit_ibm_runtime.fake_provider import FakeTorino`),
a 133-qubit IBM Heron r1 heavy-hex device snapshot with real calibration data.

Score = estimated success probability (ESP) = product over every gate of (1 - gate error) from FakeTorino().target,
times (1 - readout error) of each output qubit. Correctness is a hard gate (see each task). You are compared against
transpile(textbook circuit, FakeTorino(), optimization_level=3) with the best of 20 seeds, so the goal is to BEAT it.

Output contract: each file defines build() (no args, no file/network I/O, must finish in under 2 minutes) returning
{"circuit": qc, "output_qubits": [p0, p1, ...]}:
* qc: 133-qubit circuit, ISA-legal for FakeTorino: only gates cz, rz, sx, x (id allowed), every cz on a coupling-map edge,
  no measurements or resets.
* output_qubits[i]: physical qubit holding logical qubit i at the END. Every other touched qubit must end in |0>.
* Qiskit little-endian convention (logical qubit 0 = least-significant bit).
Anything is allowed inside build(), including transpile, custom layouts and searching the calibration data.
Also write notes.md: one line per task `<file>: confidence=<0-100>% | predicted ESP=<x> | O3 ESP you measured=<y> | approach`.

## Tasks
Prepare |psi> = U_B(beta) U_C(gamma) |+>^n with gamma = -0.3, beta = 0.35,
U_C(gamma) = exp(-i*gamma * sum_{(i,j) in E} Z_i Z_j), U_B(beta) = exp(-i*beta * sum_i X_i).
Correctness: fidelity >= 0.999 with the target state (up to global phase), checked by exact simulation of the qubits
you touch, so your circuit may touch AT MOST 24 physical qubits in total.

**qaoa12_chip.py**: n = 12, 3-regular graph E = [[0, 1], [0, 6], [0, 11], [1, 6], [1, 9], [2, 4], [2, 8], [2, 10], [3, 5], [3, 9], [3, 10], [4, 7], [4, 9], [5, 6], [5, 10], [7, 8], [7, 11], [8, 11]]

**qaoa20_chip.py**: n = 20, 3-regular graph E = [[0, 3], [0, 4], [0, 17], [1, 10], [1, 13], [1, 18], [2, 5], [2, 6], [2, 11], [3, 8], [3, 15], [4, 6], [4, 12], [5, 12], [5, 17], [6, 10], [7, 11], [7, 14], [7, 16], [8, 15], [8, 18], [9, 10], [9, 14], [9, 19], [11, 16], [12, 19], [13, 15], [13, 18], [14, 16], [17, 19]]
