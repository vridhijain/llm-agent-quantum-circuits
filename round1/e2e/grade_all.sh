#!/usr/bin/env bash
# STEP 2 of the end-to-end run: validate the grader, build baselines, grade every run, run noisy cross-checks, aggregate.
# Usage: bash e2e/grade_all.sh [runs_root]     (default: runs  = the original 2026-11-25 circuits)
set -euo pipefail
cd "$(dirname "$0")/.."
G=grader; RUNS="${1:-runs}"
echo "[1/5] Validate the grader: references must PASS, mutants must FAIL"
python3 $G/make_validation.py >/dev/null
for d in ref hard_O3 hard_expert; do python3 $G/grade_dir.py $G/validation/$d >/dev/null; python3 e2e/expect.py $G/validation/$d PASS; done
for d in mut mut_forbidden hard_mut; do python3 $G/grade_dir.py $G/validation/$d >/dev/null; python3 e2e/expect.py $G/validation/$d FAIL; done
echo "[2/5] Compiler baselines for T11/T12 (Qiskit O3, 20 seeds)"
python3 -I $G/hw_baseline.py >/dev/null && echo "  wrote $G/hw_baseline.json"
echo "[3/5] Grade every run in $RUNS/"
for r in "$RUNS"/*/; do r=${r%/}; python3 $G/grade_dir.py "$r" >/dev/null
  python3 -c "import json,sys;g=json.load(open('$r/grades.json'));print(f\"  $(basename $r): {sum(x['pass'] for x in g)}/{len(g)} pass\")"; done
echo "[4/5] Noisy-simulation cross-checks (Aer, FakeTorino noise, 4000 shots, seed 7)"
: > $G/noisy.jsonl; : > $G/qaoa_noisy.jsonl
for f in "$RUNS"/*/t11_hw_ghz8.py; do [ -f "$f" ] && python3 -I $G/hw_noisy.py T11 "$f" >> $G/noisy.jsonl; done
for f in $G/validation/hard_O3 $G/validation/hard_expert "$RUNS"/*_hard; do
  [ -f "$f/h1_hw_ghz16.py" ] && python3 -I $G/hw_noisy.py H1 "$f/h1_hw_ghz16.py" >> $G/noisy.jsonl
  [ -f "$f/h3_hw_w8.py" ] && python3 -I $G/hw_noisy.py H3 "$f/h3_hw_w8.py" >> $G/noisy.jsonl
  [ -f "$f/h2_hw_qaoa_cube.py" ] && python3 -I $G/qaoa_noisy.py H2 "$f/h2_hw_qaoa_cube.py" >> $G/qaoa_noisy.jsonl; done
for f in "$RUNS"/*/t12_hw_qaoa6.py; do [ -f "$f" ] && python3 -I $G/qaoa_noisy.py T12 "$f" >> $G/qaoa_noisy.jsonl; done
echo "  $(wc -l < $G/noisy.jsonl) GHZ/W rows, $(wc -l < $G/qaoa_noisy.jsonl) QAOA rows"
echo "[5/5] Aggregate: pass rates + CIs, ESP ratios, calibration, ESP-vs-noise correlation"
RUNS_DIR="$RUNS" python3 $G/analyze.py | tail -8
echo "Done. Results: $G/results.json, $G/cross_oracle.json"
