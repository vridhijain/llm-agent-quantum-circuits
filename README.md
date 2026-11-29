# Can AI Coding Agents Design Usable Quantum Circuits?

Code, data and prompts for the paper *Can AI Coding Agents Design Usable Quantum Circuits? A Hardware-Grounded Evaluation of LLM Agents on an IBM Heron Processor*.

We test whether LLM coding agents (Claude Haiku, Sonnet and Opus 5.5) produce quantum circuits that are **usable**: the code runs, the circuit matches its mathematical definition, it is legal on a real device (native gates and qubit connectivity), and its estimated success probability (ESP) is at least that of Qiskit's compiler at optimization level 3. Correctness is checked with no AI model in the loop: exact simulation, MQT QCEC equivalence checking and stabilizer proofs. Everything runs on `FakeTorino`, a calibration snapshot (2025-02-26) of IBM's 133-qubit Heron r1 processor; no IBM account is needed.

## Repository layout

| Folder | Contents |
| --- | --- |
| [`round1/`](round1/) | 12 main tasks + 3 hard tasks, the 9 exact prompts, all 81 agent circuits, the grader, 16 mutant circuits that validate it, noisy-simulation results and analysis |
| [`round2/`](round2/) | Scaling study: GHZ at 64 and 100 qubits, QAOA MaxCut at 12 and 20 nodes, agent circuits, compiler and heuristic baselines, grading scripts |
| [`teaching_kit/`](teaching_kit/) | A 30-minute live session: checker (`check.py`), prompts, backup circuits, run sheet |
| [`verify/esp_check.py`](verify/esp_check.py) | A 16-line ESP check written straight from the paper's Eq. 3, independent of the grader |

## Reproduce the results

Requires Python 3.11 or newer (we used 3.13).

```bash
python3 -m venv qenv && source qenv/bin/activate
pip install -r requirements.txt

# Round 1: verify files, then regrade all 81 circuits (~10 min on 2 cores)
cd round1
sha256sum -c MANIFEST.sha256 | grep -v ': OK'   # no output = every file intact (macOS: shasum -a 256 -c)
bash e2e/grade_all.sh                            # expect 81/81 pass; all 16 mutants rejected

# Round 2: regrade the scaling study (~4 min)
cd ../round2
python3 grade_scale.py runs/haiku_ghz runs/sonnet_ghz runs/opus_ghz runs/haiku_qaoa runs/sonnet_qaoa runs/opus_qaoa baselines/compiler_O3

# Independent ESP check of the best QAOA circuit (expect CZ 18, ESP 0.7925)
cd ../round1
python3 ../verify/esp_check.py runs/opus_hard/h2_hw_qaoa_cube.py

# Teaching kit self-test (~13 s, prints READY)
cd ../teaching_kit && python3 selftest.py
```

Run the checksum check **before** grading: grading rewrites the `grades.json` files.

## Main results

| | Compiler (O3, best of 20) | Best agent |
| --- | --- | --- |
| Correctness (94 circuits) | – | 94/94 correct |
| GHZ, 64 qubits (ESP) | 0.0639 | 0.1735 (+172%) |
| QAOA, 20 nodes (ESP, CZ gates) | 0.3411, 119 CZ | 0.5521, 54 CZ (+62%, Opus) |

A 24-line calibration-aware heuristic with no AI reaches 0.1688 on GHZ-64, within 3% of the best agent. See the paper for the full results, the noisy-simulation cross-checks and the threats to validity.

## Notes

- Agent outputs are not deterministic; rerunning the agents produces different circuits. The grader and baselines are deterministic (seed 7).
- One agent circuit (`round1/runs/sonnet_hard/h1_hw_ghz16.py`) imports NetworkX, which is why it is in `requirements.txt`.
- About 70 minutes into its run, the round-2 Opus QAOA agent received one message asking it to finish within 10 minutes (no task hints). See `round2/README.md` and the paper's threats section.

## Citation

If you use this work, please cite the paper (citation details will be added on publication).