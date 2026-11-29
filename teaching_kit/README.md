# Agent → excellent quantum circuits: live-session kit

A 30-minute live demo for a lab audience: how to get AI coding agents to produce quantum circuits that are
**correct, chip-ready and better than the default compiler** — and how to prove it.

## Setup (once, ~5 min)
```bash
pip install qiskit==2.6.2 qiskit-aer==0.18.4 qiskit-ibm-runtime==0.52.1 mqt.qcec==3.12.0
python selftest.py          # must print READY
```
For the live agent part you also need Claude Code installed and logged in (`claude`). No IBM account needed:
everything runs on FakeTorino, a data snapshot of IBM's 133-qubit Torino chip (calibration of 2025-02-26).

## What's here
| File | What it does |
| --- | --- |
| `check.py` | The live checker. `python check.py <task> <file.py> [--noisy]`. Tasks: `qft5`, `qaoa4`, `ghzN_chip` (any N, e.g. `ghz32_chip`). Prints PASS/FAIL per check and a verdict. |
| `qcheck.py` | The checking library (readable, ~200 lines): exact simulation, QCEC proof, stabilizer proof at any size, chip rules, ESP, compiler baseline, noisy simulation, a calibration-aware GHZ baseline. |
| `scale_demo.py` | GHZ-8…64 on the chip: compiler vs calibration-aware, every circuit proven correct. ~10 s. |
| `prompts/` | Ready-to-paste prompts for each demo step. |
| `backups/` | Real agent outputs for every step, in case a live run is slow or fails (see below). |
| `RUNSHEET.md` | Minute-by-minute script: what to type, what to say, what to do if something breaks. |
| `selftest.py` | Pre-flight: runs every demo step on the backups. Run the day before and 10 min before. |

## Where the backups came from (say this if asked)
- `backups/vague/qft_vague.py` — Claude Sonnet 5.5 given `prompts/1_vague.txt` (2026-11-27).
- `backups/precise/qft5_precise.py` — Claude Haiku 5.5, one-shot, from the study (2026-11-25).
- `backups/planted_bug/qaoa4_bug.py` — **hand-planted** factor-of-2 bug (RZZ(γ) and RX(β) instead of RZZ(2γ) and RX(2β)); `qaoa4_correct.py` is the fixed reference.
- `backups/chip/ghz16_agent.py` — Claude Opus 5.5, hard tier of the study.
- `backups/ghz32/ghz32_chip.py` — Claude Sonnet 5.5 given the GHZ-32 prompt (2026-11-27).

## Results these backups produce (verified)
| Demo | Result |
| --- | --- |
| Vague QFT prompt | Passed (QCEC proof), standard Qiskit convention |
| Planted QAOA bug | Caught: fidelity 0.621, diagnosed as the 2γ bug |
| GHZ-16 on chip | ESP 0.7075 vs compiler 0.5867 → 1.21×; noisy sim 0.696 |
| GHZ-32 on chip | ESP 0.4499 vs compiler 0.2370 → 1.90×; noisy sim 0.458 |
| Scale demo | ratio 1.20× (n=8) → 1.90× (32) → 2.11× (48) → 2.64× (64) |
