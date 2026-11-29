# Scaling tier A: GHZ on the chip (2 tasks)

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
**ghz64_chip.py**: 64-qubit GHZ state (|0^64> + |1^64>)/sqrt(2).
**ghz100_chip.py**: 100-qubit GHZ state (|0^100> + |1^100>)/sqrt(2).
Correctness is checked exactly with a stabilizer proof, so keep the circuit Clifford (rz angles multiples of pi/2).
