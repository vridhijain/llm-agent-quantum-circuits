# Receipts: LLM coding agents on hardware-ready quantum circuit generation (2026-11-25)
Requirements: qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1, mqt.qcec 3.12.0.
- spec/TASKS.md, spec/HARD.md — exact task specs the agents saw.
- runs/<model>_<condition>/ — agent submissions (t*.py / h*.py), notes.md (self-reported confidence), grades.json, scratch work.
- grader/grade_one.py — oracle-based grader for one file; grade_dir.py grades a directory.
- grader/make_validation.py + validation/{ref,mut,mut_forbidden,hard_O3,hard_expert,hard_mut} — grader validation (refs must pass, mutants must fail).
- grader/hw_baseline.py, hard_common.py — Qiskit O3 best-of-20 and calibration-aware "expert" baselines.
- grader/hw_noisy.py, qaoa_noisy.py — Aer noisy-simulation cross-checks; analyze.py — aggregates, Wilson CIs, Spearman.
Rerun: `python3 grader/grade_dir.py runs/opus_hard` ; `python3 grader/make_validation.py && python3 grader/grade_dir.py grader/validation/mut` ; `python3 grader/analyze.py`

## End-to-end run (added 2026-11-27)
- `prompts/original/` — the exact 9 prompts used on 2026-11-25 (one per agent run).
- `e2e/run_agents.sh <out_dir>` — STEP 1: regenerate circuits with Claude agents via the Claude Code CLI (needs `claude` logged in).
  Each run gets an isolated folder with only the spec; tool permissions enforce one-shot vs tool-using. `DRY_RUN=1` prints commands.
- `e2e/grade_all.sh [runs_dir]` — STEP 2: validate grader (refs PASS / mutants FAIL), O3 baselines, grade all runs,
  noisy simulations, aggregate. On the original `runs/` it reproduced all 81 grades and every ESP exactly (~10.5 min, 2 CPUs).
- New agent runs give different circuits (LLMs are not deterministic); the original circuits stay in `runs/`.
