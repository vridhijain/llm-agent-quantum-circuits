# Scaling study (round 2): AI agents designing chip-ready circuits at larger sizes (2026-11-27/28)

Setup: pip install qiskit==2.6.2 qiskit-aer==0.18.4 qiskit-ibm-runtime==0.52.1 mqt.qcec==3.12.0

- spec/SCALE_GHZ.md, spec/SCALE_QAOA.md — exact task files the agents read; spec/qaoa_graphs.json — graphs + angles.
- prompts/ — the 6 exact agent prompts (3 models x 2 families). All agents: tool-using, 1 try, isolated folder.
- runs/<model>_<family>/ — agent circuits (*_chip.py), notes.md (self-reported), grades.json, scratch work.
- baselines/compiler_O3/ — compiler's best circuits (O3, best of 20 seeds); baselines_scale.json — all baselines
  incl. "O3 avoiding broken couplers" and the calibration-aware heuristic.
- grade_scale.py — grader: chip rules, correctness (GHZ: stabilizer proof any size; QAOA: exact sim <= 24 qubits), ESP.
- noisy_all.py — noisy second opinion (Aer MPS + FakeTorino noise); results in noisy_scale.jsonl.
- qcheck.py — shared checking library (same as the live-session kit).

Regrade (exact, ~1 min):  python3 grade_scale.py runs/*      Add --noisy for noisy sims (slow).   Per-file noisy:  python3 noisy_all.py <file>
Note: FakeTorino (Feb 2025) contains 11 broken couplers (error 1.0); plain O3 uses some at 100 qubits (ESP 0).
Note: about 70 minutes into its run, the Opus QAOA agent received one coordinator message asking it to finalize within 10 minutes (no task hints).
