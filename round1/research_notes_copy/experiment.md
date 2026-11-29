# Original experiment (run 2026-11-25): LLM coding agents on hardware-ready circuit generation

All artifacts in /home/claude/exp/ (spec/, runs/, grader/). Every number below was produced by scripts in exp/grader/ and is in results.json, cross_oracle.json, noisy.jsonl, qaoa_noisy.jsonl, hw_baseline.json, and runs/*/grades.json.

## Setup
- Software: qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1, mqt.qcec 3.12.0, Python 3.13.
- Device: FakeTorino (IBM Heron r1, 133 qubits, heavy-hex, basis {cz, rz, sx, x}), calibration snapshot dated 2025-02-26.
- Agents: 3 Claude models (Haiku 5.5, Sonnet 5.5, Opus 5.5), each run as an independent fresh agent that saw only the task spec (never the grader, references or the other runs). Conditions:
  - one-shot: write files only, no code execution (honor-system rule; no scratch files were found in one-shot dirs, but compliance cannot be proven);
  - tool-using agent: may run Qiskit to self-test;
  - hard tier: tool-using, 3 harder device tasks, with an explicit instruction to beat transpile(optimization_level=3).
- One sample per model × condition × task (no pass@k). Total: 6 runs × 12 tasks plus 3 runs × 3 hard tasks = 81 graded submissions.

## Task suite (exp/spec/TASKS.md, HARD.md): contamination-resistant perturbations
- T01 GHZ-5.
- T02 GHZ-12 with nearest-neighbour line only, 2Q depth ≤ 6.
- T03 W-5 (exact).
- T04 W-8 with nearest-neighbour line only, no 3-qubit gates.
- T05 QFT-5 (math definition, little-endian, +phase).
- T06 QFT-6 with no final swaps (U = R·F, SWAP gates forbidden).
- T07 inverse QFT-4.
- T08 Grover-4 with marked state 11 and P ≥ 0.95 (forces exactly 3 iterations: k=2 gives 0.908).
- T09 Grover-3 with two marked states {5,6}, P ≥ 0.99 (forces k=1).
- T10 QAOA p=1 on a 4-node graph defined as exp(−iγΣZZ), so RZZ needs 2γ (factor-of-2 trap).
- T11 GHZ-8 ISA-legal on Torino.
- T12 QAOA p=1 on a 6-ring ISA-legal on Torino. Heavy-hex has no 6-cycles (shortest is 12), so routing or clever design is required.
- Hard tier: H1 GHZ-16, H2 QAOA p=1 on the 8-node cube graph (12 edges), H3 W-8. All on Torino ISA, scored by ESP.
- Prebuilt algorithm circuits (QFT/QFTGate, grover_operator, QAOAAnsatz, StatePreparation, initialize, UnitaryGate, PauliEvolutionGate) are forbidden in T01–T10.

## Grader and oracles (exp/grader/grade_one.py)
- State tasks: exact statevector fidelity ≥ 0.999 against a numpy target built from the math definition.
- Unitary tasks: two independent oracles.
  - (1) numpy process fidelity vs DFT matrix definition.
  - (2) MQT QCEC formal equivalence vs Qiskit's own library QFTGate/QFT(do_swaps=False) reference. The definitions were pre-checked: QFTGate(n) == DFT(+) and QFT(do_swaps=False) == R·DFT (Operator.equiv True).
- Constraint checks: adjacency of every 2Q gate after decomposition to {u, cx}, gate arity, 2Q depth, swap ban, and a forbidden-API scan of code tokens.
- Hardware tasks:
  - ISA legality: only cz/rz/sx/x/id, and every cz on a Torino coupling edge.
  - Correctness: compact onto active qubits, then fidelity ≥ 0.999 with the target placed on output_qubits, and all other touched qubits must be |0⟩.
  - ESP = Π(1 − gate error) over all gates × Π(1 − readout error) over output qubits, from the FakeTorino target.

## Grader validation (receipts)
- 12/12 reference solutions pass, and 12/12 deliberately broken mutants fail, each for the intended reason:
  - missing CX: fidelity 0.25;
  - correct GHZ but 2Q depth 11 > 6;
  - W half-angle error: fidelity 0.576;
  - correct W but non-adjacent CX;
  - QFT sign flip: process fidelity 0.0039, QCEC not_equivalent;
  - QFT-noswap with swaps: process fidelity 0.0156;
  - forward instead of inverse QFT: process fidelity 0.0156;
  - Grover k=2: P = 0.908;
  - Grover-3 over-rotated: P = 0.25;
  - QAOA RZZ(γ) instead of RZZ(2γ): fidelity 0.621;
  - non-ISA GHZ;
  - ISA-legal QAOA with angle error: fidelity 0.491.
- A forbidden-API mutant (real QFTGate use) is caught.
- Hard tier: 3/3 baselines pass; 3/3 mutants (dirty ancilla, wrong output mapping, half-angle W) fail.
- The two oracles (QCEC and numpy) agreed on every unitary-task case.
- GRADER BUGS FOUND AND FIXED during the run, important as a methodology lesson:
  - v1 regex scanned comments, so Haiku one-shot's correct, QCEC-verified QFT solutions on T05–T07 were marked FAIL because the word "QFT" appeared in a comment. Left in, this would have produced a false finding that "Haiku one-shot fails QFT 0/3". Fixed by scanning code tokens only, then re-validated.
  - v2 glob picked up agents' scratch files (e.g. h2_search.py) as submissions. Fixed by whitelisting deliverable names.

## Results 1 — logical correctness is saturated
- All 6 runs × 12 tasks passed: 72/72. Per run 12/12, Wilson 95% CI [0.757, 1.0]. Hard tier 9/9 passed.
- That includes Haiku one-shot, without running any code.
- Every perturbation trap was avoided:
  - QFT without swaps;
  - Grover k=3 (P = 0.9613 in every run);
  - the QAOA 2γ factor;
  - line-constrained GHZ in depth 6 (every run used middle-out);
  - exact W cascades on a line.
- So with precise, math-level specs, current Claude-family agents do not make the convention errors the literature lists (bit order, swap convention, angle factor). Contrast: QCircuitBench's Codex/gpt-5.2-codex agent scored 0 on QFT and W state (see benchmarks.md), and the ORNL audit showed harness and spec problems swing scores from 0% to 94%. Interpretation: how precise the spec is and how the harness is built may matter more than model ability for these textbook families.
- Self-reported confidence: mean 89.4% vs 100% actual pass rate (n=81), Brier 0.022, so agents were under-confident. Haiku one-shot gave 45–50% on T11/T12 and passed both.

## Results 2 — hardware cost: where agents differ (ESP; higher is better)
Baselines:
- T11: textbook circuit + O3, best of 20 seeds = 0.7132 (7 CZ).
- T12: O3 best of 20 seeds = 0.7205; median 0.6575; 22 CZ.
- H1: O3 best-20 = 0.5867; my "expert" calibration-aware baseline (Prim-grown low-error spanning tree, then GHZ fan-out along it) = 0.7062.
- H2: O3 best-20 = 0.6776 (45 CZ); expert (greedy low-error region layouts × seeds) = 0.6776 (61 CZ).
- H3: O3 best-20 = 0.6942; expert (best of top-30 low-error 8-paths) = 0.8131.

Main suite (agents were not told to beat O3):
- T11: 5 of 6 runs simply called transpile and got exactly 0.7132 (ratio 1.000). Sonnet one-shot wrote a calibration-aware DFS for the lowest-error 8-qubit path and got 0.7233 (+1.4%), the only one to beat O3.
- T12 ratios vs O3 best-20:
  - Opus agent: 0.746 (1.035), only 9 CZ;
  - Opus one-shot: 0.7253 (1.007, 18 CZ);
  - Sonnet agent: 0.7153 (0.993);
  - Haiku agent: 0.7141 (0.991);
  - Haiku one-shot: 0.6907 (0.959);
  - Sonnet one-shot: 0.6573 (0.912, below the O3 median).

Hard tier (told to beat O3):

| Task | Haiku | Sonnet | Opus |
|---|---|---|---|
| H1 ESP (×O3 / ×expert) | 0.7075 (1.206 / 1.002) | 0.7056 (1.203 / 0.999) | 0.7075 (1.206 / 1.002) |
| H2 ESP (×O3) | 0.6918 (1.021), 50 CZ | 0.7363 (1.087), 45 CZ | 0.7925 (1.169), 18 CZ |
| H3 ESP (×O3 / ×expert) | 0.8082 (1.164 / 0.994) | 0.8224 (1.185 / 1.011) | 0.8141 (1.173 / 1.001) |

- All five H1 circuits (3 agents + 2 baselines) used exactly 15 CZ. The gains come from choosing qubits using calibration data, not from fewer gates. Haiku and Opus found the same optimum.
- H2 (Opus): an 18-CNOT SWAP-free parity network found by beam search, exploiting the |+⟩ input. That is 60% fewer CZ than O3 (45). This is a structural design insight the compiler does not find.
- H2 (Sonnet): calibration-weighted RZZ/SWAP routing beam search.
- H3: Sonnet and Opus used 13 CZ with a 1-CZ first split and optimised angles, vs 14 for O3.
- Opus's 18-CZ H2 and 9-CZ T12 were re-verified independently: OpenQASM 2 text round-trip, then the Aer statevector engine, then fidelity 1.0.
- Agent self-predicted ESP matched the measured value to 4 decimals (they computed it themselves). Opus H2's notes predicted 0.7920; its final file, refined 2 sx after the notes were written, measured 0.7925.
- Effort (from run metadata):
  - Haiku hard: 16 tool calls, about 10.6 min.
  - Sonnet hard: 45 tool calls, about 30 min.
  - Opus hard: about 50 min, including a server-restart interruption.
  - Main suite, tool-using: Haiku 31 calls / 4.8 min; Sonnet 6 calls / 1.3 min; Opus 21 calls / 9.8 min.

## Results 3 — does ESP agree with noisy simulation? (independent check of the cost metric)
- Aer matrix-product-state simulator with NoiseModel.from_backend(FakeTorino), 4000 shots, seed 7.
- GHZ/W: Hellinger fidelity vs the ideal distribution. Examples:
  - T11 O3 baseline: ESP 0.7132, Hellinger 0.704.
  - H1 O3: 0.587 / 0.579; H1 expert: 0.706 / 0.691; H1 Sonnet: 0.706 / 0.700.
  - H3 O3: 0.694 / 0.711; H3 expert: 0.813 / 0.819; H3 Sonnet: 0.822 / 0.836.
  - Pooled Spearman ρ(ESP, Hellinger) = 0.805 (n=16).
  - Within-task ρ is low on T11 (0.18) and H1 (0.10), because ESP differences there are below about 1% (ties at 0.7075/0.7132), under the shot-noise resolution (about ±0.007). On H3 ρ = 1.0.
- QAOA: "retained signal" = (noisy⟨cut⟩ − random)/(ideal⟨cut⟩ − random). The specified angles give ideal ⟨cut⟩ below random (T12 2.056 vs 3; H2 4.76 vs 6), because the tasks test construction of a specified unitary, not angle optimisation.
  - H2: Opus 0.920 (best, matches its best ESP); Haiku 0.863; O3 0.844; expert 0.819; Sonnet 0.793.
  - Sonnet's H2 has the 2nd-best ESP (0.736) but the worst retained signal. ESP and the task-relevant noisy metric disagree.
  - T12: Opus agent 0.862 (best on both); Sonnet one-shot 0.745 (worst on both).
  - Pooled ρ = 0.418 (n=11).
  - Lesson: ESP is a good proxy for large gaps (about 20%) but not for 1–9% differences. Final rankings need a task-relevant noisy metric, or real hardware.

## Limitations
- n=1 sample per cell, so no pass@k and wide CIs.
- Only Claude-family models: no cross-vendor comparison.
- The spec and grader were written by the coordinating model (also Claude). Oracles are external tools, but the task selection could favour the same family.
- The specs are unusually precise (math definitions given). Real users' prompts are vaguer, so these results are an upper bound for correctness.
- One-shot compliance is honor-system.
- ESP ignores idle decoherence and crosstalk; the noisy simulation uses the same calibration snapshot (independent of the ESP formula, not of the calibration). Snapshot is Feb 2025; Torino is 1–2 generations behind IBM's current fleet.
- No real-QPU run.
- Shot noise is about ±0.01.
- Tasks are perturbations of standard algorithms, so contamination is reduced but not eliminated.
