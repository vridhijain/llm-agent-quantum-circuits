# Run-sheet: 30-minute live session (lab audience)

**Title:** Getting AI agents to write *excellent* quantum circuits — and proving it
**Promise to the audience:** 4 rules you can use tomorrow, each shown live with a number.

## Before
- **Day before:** `python selftest.py` → READY. Run `claude` once to confirm login.
- **10 min before:** `python selftest.py` again. Open 2 terminals in the kit folder, font size ≥ 20.
- Have `RUNSHEET.md` open on your laptop only (not the projector).

## Timeline

| Time | Rule | Type this | Say this (key line) |
| --- | --- | --- | --- |
| 0:00–0:03 | Opening | **Terminal 2:** `mkdir -p live && cd live && claude -p "$(cat ../prompts/5_chip_ghz32.txt)" --model sonnet --permission-mode dontAsk --allowedTools "Read Write Edit Bash(python3 *)"` | "Agents now pass 90%+ of IBM's quantum coding tests. For a hardware lab that's not the question. The question is: is the circuit correct, chip-ready, and better than the compiler? I've started an agent on a 32-qubit chip task. It cooks while we talk." |
| 0:03–0:09 | **1. Say exactly what you mean** | `cat prompts/1_vague.txt` then `python check.py qft5 backups/vague/qft_vague.py`. Then `cat prompts/2_precise.txt` | "The vague prompt passed. But 'QFT' has at least four conventions: swaps or not, qubit order, sign. Look at the last line: the checker tells you *which* QFT you got. The precise prompt pins the convention and makes the agent verify itself. In my study, precise specs gave 81 of 81 correct circuits." |
| 0:09–0:14 | **2. Check with something that isn't the AI** | `python check.py qaoa4 backups/planted_bug/qaoa4_bug.py` | "This runs, looks right, and gives plausible histograms. It's wrong: RZZ(γ) and RX(β) instead of RZZ(2γ) and RX(2β), fidelity 0.62. I planted this one on purpose because it's the classic mistake. Only an exact check catches it. Also check your checker: my first grader wrongly failed correct QFTs because the word 'QFT' was in a comment." |
| 0:14–0:24 | **3. Give it the chip data and a target to beat** | `cat prompts/4_chip_ghz16.txt`, then `python check.py ghz16_chip backups/chip/ghz16_agent.py`, then `python scale_demo.py` | "Same 15 CZ gates as the compiler, but a 21% higher success probability, because it picked better qubits. A 24-line heuristic with no AI does almost the same; the agent rediscovered that idea in minutes. And the gap grows: at 64 qubits the calibration-aware choice is 164% above the default compiler. The real design win in my study was on QAOA: Opus used parity networks, with 18 CZ instead of the compiler's 45 on 8 nodes, and 54 instead of 119 on 20 nodes, a 62% higher success probability." |
| 0:24–0:27 | **4. Confirm the score independently** | `python check.py ghz16_chip backups/chip/ghz16_agent.py --noisy` (~12 s) | "ESP said 0.71, the noisy simulation says 0.70: they agree here. But in my study, on QAOA, the agent with the 2nd-best ESP was *worst* under noise. Agents optimise whatever score you hand them." |
| 0:27–0:30 | Reveal + close | **Terminal 1:** `python check.py ghz32_chip live/ghz32_chip.py`. If not finished: `python check.py ghz32_chip backups/ghz32/ghz32_chip.py` | "Live result: [read the ratio]. Earlier, the same prompt gave a success probability 90% above the compiler's, proven correct on 32 qubits. Four rules: say exactly what you mean; check with something that isn't the AI; give it the chip and a target; confirm the score independently. The kit is yours: one command checks any circuit." |

## If something breaks
| Problem | Do this |
| --- | --- |
| Live agent still running at 0:27 | Use the backup line in the last row; say "this is the same prompt's earlier run". |
| `claude` not logged in / no network | Skip the live start. Every step has a backup; say so openly. |
| A check takes too long | `scale_demo.py 8 16 32` instead of the full run. Skip `--noisy` and quote: "noisy sim 0.696 vs ESP 0.708". |
| Live agent output FAILS a check | Great teaching moment: read the FAIL line aloud. That is rule 2 working. |

## Closing slide: the 4 rules
1. **Say exactly what you mean**: math, qubit order, constraints.
2. **Check with something that isn't the AI**: exact simulation, QCEC proof, stabilizer proof.
3. **Give it the chip data and a target to beat**: calibration + "beat O3".
4. **Confirm the score independently**: noisy simulation, then real hardware.
   Bonus: check your checker.

## Likely questions (lab audience)
| Question | Honest answer |
| --- | --- |
| "Isn't O3 a weak baseline?" | It's the default most people use. Calibration-aware tools (e.g. mapomatic) exist; my 24-line heuristic is that idea, and agents roughly tie it (within 3% at 64 qubits) rather than clearly beat it. |
| "Real hardware?" | Not yet. Everything is on a Feb-2025 Torino snapshot, 1–2 generations old. A real-QPU run is the next step. |
| "Does this scale beyond GHZ?" | GHZ is easy (a tree). QFT and QAOA at scale is the next experiment. |
| "Does model size matter?" | For correctness, no: all three models scored 100% with precise specs. For hardware design, only the largest model changed circuit structure (parity networks on QAOA). |
| "How long do agents take?" | GHZ-32 took Sonnet under a minute. On the 12- and 20-node QAOA tasks, Haiku took 21 min, Sonnet 13 min and Opus 81 min. |
| "What does ESP miss?" | Idle decoherence and crosstalk. That's why rule 4 exists. |
