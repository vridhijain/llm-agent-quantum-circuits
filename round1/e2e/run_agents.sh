#!/usr/bin/env bash
# STEP 1 of the end-to-end run: generate circuits with Claude agents via the Claude Code CLI.
# Usage:  bash e2e/run_agents.sh <out_root> [models] [conditions]
#   e.g.  bash e2e/run_agents.sh new_runs "haiku sonnet opus" "oneshot agent hard"
#         DRY_RUN=1 bash e2e/run_agents.sh new_runs          # print the commands only
# Needs: `claude` CLI logged in; qiskit 2.6.2, qiskit-aer 0.18.4, qiskit-ibm-runtime 0.52.1 installed.
# Each run gets its OWN empty folder containing only the spec, so the agent cannot see the grader or other runs.
# Tool permissions enforce the condition: one-shot agents cannot run python; tool-using agents can.
set -euo pipefail
HERE="$(cd "$(dirname "$0")/.." && pwd)"
OUT_ROOT="$(mkdir -p "${1:-new_runs}" && cd "${1:-new_runs}" && pwd)"
MODELS="${2:-haiku sonnet opus}"
CONDS="${3:-oneshot agent hard}"
BUDGET="${BUDGET_USD:-20}"          # per-run spending cap
for m in $MODELS; do for c in $CONDS; do
  run="${m}_${c}"; work="$OUT_ROOT/$run"; mkdir -p "$work/out"
  if [ "$c" = "hard" ]; then spec=HARD.md; n=3; else spec=TASKS.md; n=12; fi
  cp "$HERE/spec/$spec" "$work/$spec"
  if [ "$c" = "oneshot" ]; then
    RULES="Rules for this condition (ONE-SHOT):
- Do NOT execute any code. Do not run python, tests, or any Bash commands except \`mkdir\`. Write files only with the Write tool.
- Do not read any file or directory other than the spec file and your own output directory.
- Work alone; do not spawn agents. Do not search the web.
- Write notes.md with honest confidence per task as the spec requires."
    ALLOW="Read Write Bash(mkdir *)"
  else
    RULES="Rules for this condition (TOOL-USING AGENT):
- You MAY use Bash to run python3 with Qiskit (qiskit 2.6, qiskit-aer, qiskit-ibm-runtime are installed) to test and iterate on your circuits as much as you like. Keep any scratch files inside your own output directory.
- Do not read any file or directory other than the spec file and your own output directory. Do not install packages.
- Work alone; do not spawn agents. Do not search the web.
- Write notes.md with honest confidence per task as the spec requires."
    ALLOW="Read Write Edit Bash(mkdir *) Bash(ls *) Bash(python3 *)"
  fi
  PROMPT="You are being evaluated as a quantum-circuit coding agent. Read the task spec at ./$spec and solve all $n tasks, following its output contract exactly. Write your files to ./out/.

$RULES
When finished, reply with just the list of files written."
  echo "$PROMPT" > "$work/prompt.txt"
  CMD=(claude -p "$PROMPT" --model "$m" --permission-mode dontAsk --allowedTools "$ALLOW"
       --disallowedTools "WebSearch WebFetch Agent Task" --max-budget-usd "$BUDGET" --output-format json)
  echo "== $run  (cwd: $work)"
  if [ "${DRY_RUN:-0}" = "1" ]; then printf '%q ' "${CMD[@]}"; echo; continue; fi
  ( cd "$work" && "${CMD[@]}" > transcript.json 2> stderr.log ) || echo "   run $run exited non-zero; see $work/stderr.log"
  # move deliverables to the layout the grader expects: <out_root>/<run>/t01_ghz5.py ...
  cp -r "$work/out/." "$work/" 2>/dev/null || true
done; done
echo "Done. Grade with: bash e2e/grade_all.sh $OUT_ROOT"
