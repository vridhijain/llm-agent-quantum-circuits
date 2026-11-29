# Agentic / tool-using LLM approaches to quantum circuit design and their hardware-awareness (2023 to Nov 2026)

Scope note: State as of 2026-11-25. All numbers come from the primary arXiv HTML/abstract pages or IBM docs, fetched in this session. Where a page was truncated, rate-limited, or gave only figures (not text), that is stated. arXiv 2603.16216 ("Generative AI for Quantum Circuits and Quantum Code: A Technical Review and Taxonomy") was rate-limited twice by WebFetch and could not be read.

## Q1. Which papers report LLM agents with execution feedback for quantum code, what tools were in the loop, and what is the gain from feedback vs one-shot?

### Takeaway
Execute-test-repair loops reliably raise functional pass rates. The largest clean number is Qiskit-HumanEval pass@1 going from 68.9% zero-shot to 85.4% with 5 test-feedback repair steps (Claude Opus 4.6, arXiv 2603.22184). Other systems report gains as relative or figure-only numbers (QAgent "up to 71.6%", QCoder "largest gain at first refinement"). Most of the gain comes from the first 1-2 repair rounds. RAG over docs is mixed to neutral. Nearly all feedback is from ideal simulators or unit tests, not from devices.

### Cited Findings

**Agentic execute-test-repair systems (code generation)**

- **"Revisiting Quantum Code Generation: Where Should Domain Knowledge Live?" (arXiv 2603.22184; QCentroid; 2026, the date is not printed but the paper evaluates Claude Opus 4.6 / GPT-5.2).**
  - Benchmark: Qiskit-HumanEval, 151 tasks, pass@1.
  - Zero-shot range: 42.4% (Haiku 3.5) to 69.5% (Sonnet 4.6). Opus 4.6 and Gemini Pro 3 each reach 68.9%.
  - Agent with 1 repair step: up to 80.8% (Opus 4.6). Agent with 5 repair steps: up to 85.4% (Opus 4.6), about 9 s per task.
  - The loop returns only the Python error or failed assertion. Prompt and context are unchanged and no ground truth is revealed.
  - The authors say agentic feedback improved every model.
  - RAG (text-embedding-3-large + FAISS, k=4, over Qiskit docs + source) is mixed: GPT-4.1 went 47.0% to 51.7%, GPT-5.2 went 61.6% to 60.3%. Larger k hurt.
  - Comparison point: the fine-tuned Granite-20B Qiskit Code Assistant baseline scores 46.53% on QHE.
  - The abstract's "60-65%" zero-shot figure does not match the table values.
  - Source: [arXiv 2603.22184](https://arxiv.org/pdf/2603.22184)
- **QAgent (arXiv 2508.20134v1; Fu, Chen, Jiang, Indiana University).**
  - Multi-agent OpenQASM system with: a Tools-augmented Coder (gate application, oracle generation, formatting tools); RAG over an algorithm database and test templates; a Test Agent that builds test suites with randomized oracles; local Qiskit simulation; a CoT Reflection Agent for multi-round self-repair; and a hierarchical fallback from Dynamic Coder to Tools Coder.
  - Models: Qwen3-235B-A22B, Qwen2.5-Coder-32B and Qwen2.5-Coder-7B. 5 repeats per experiment.
  - Benchmarks: Level-1 has 5 tasks from QCircuitNet (BV, DJ, Grover, phase estimation, W-state; up to 12 qubits). Multi-algorithm has 15 composite tasks.
  - Headline: "up to 71.6% improvements" in QASM correctness over static LLM generators.
  - Ablations: removing few-shot drops the Dynamic Coder by up to 69%. Removing the analysis component costs 5.2%.
  - Extra reflection rounds give negligible gains for the Dynamic Coder but significant gains for the Tools Coder.
  - Composite tasks: above 50% with 2 algorithms (235B/32B). All models struggle at 3 or more algorithms, and the 7B model gets 0.
  - Exact pass@3 per-condition values appear only in figures.
  - Internal inconsistency: the budget is given as 1 candidate/3 reflections in §2.2 but 3 candidates/5 rounds in §2.4/§5.4.
  - Source: [arXiv 2508.20134v1](https://arxiv.org/html/2508.20134v1)
- **QCoder Benchmark (arXiv 2510.26101v2; Univ. of Tokyo et al.; INLG 2025).**
  - Simulator feedback is classified as WA (wrong answer), DLE (depth limit exceeded), UME, UGE (unsupported gate) or RE (runtime error), and fed back into the prompt.
  - Dataset: 58 problems, about 30 human submissions per problem, 1,740 problem-solution pairs.
  - Single-attempt accuracy: o3 65.52%; DeepSeek-R1-Distill-Llama-70B 29.31%; GPT-4o-mini 18.97%; GPT-3.5-turbo 10.34%; Qwen-1.5-14B 10.34%. Averaged human submissions: 39.98%.
  - Refinement numbers are given only in a figure. The largest gain is from iteration 1 to 2, and o3 does not improve monotonically over 15 iterations.
  - The abstract claims o3 reaches "up to 78%", but the body reports 65.52%. The text also says "GPT-4o", but the tables use GPT-4o-mini.
  - Source: [arXiv 2510.26101v2](https://arxiv.org/html/2510.26101v2)

**RL with simulator- or QPU-verified rewards (tool in the training loop rather than the inference loop)**

- **QUASAR (arXiv 2510.00967v1; Yu, Uotila, ..., Bo Zhao; Aalto et al.).**
  - Method: SFT then agentic RL (GRPO, Verl-Tool) on Qwen3-4B-Instruct-2507.
  - A "Quantum Tool Server" over HTTP runs simulation and computes rewards. The rewards are hierarchical:
    - syntax: -1 if the Qiskit QASM3 parser fails;
    - distribution: 1 - Jensen-Shannon distance to the ground-truth distribution;
    - qubit-mismatch penalty;
    - normalized expectation value;
    - optimization-progress reward.
  - Test set: 580 cases over 12 graph-optimization problems.
  - Pass@1 / Pass@10 results:

    | Model | Syntactic correctness (SCR) | Success rate of expectation value (SREV) | High-quality circuit rate (HQCR) |
    |---|---|---|---|
    | Quasar | 99.31 / 100% | 22.41 / 33.10% | 17.24 / 27.24% |
    | SFT-only | 97.41 / 99.65% | 18.97 / 31.55% | 15.17 / 23.62% |
    | GPT-5 | 87.07 / 90.52% | 10.00 / 27.07% | 6.90 / 16.55% |
    | GPT-4o | 87.93 / 88.79% | 9.83 / 18.62% | 6.38 / 12.07% |
    | DeepSeek-V3 | 94.83 / 98.97% | 12.24 / 26.38% | 10.00 / 16.38% |

  - Ablation: removing the relative-entropy reward term collapses Pass@1 SREV to 5.17%. A validity-only reward reaches 18.79% SREV vs 22.41% for the full reward.
  - The text cites a cold-start SREV of 19.41, but Table 1 lists 19.84.
  - Source: [arXiv 2510.00967v1](https://arxiv.org/html/2510.00967v1)
- **Agent-Q (arXiv 2504.11109v2, 1 Sep 2025; Jern, Uotila, Yu, Zhao; IEEE QCE 2025, DOI 10.1109/QCE65121.2025.00179).**
  - Supervised fine-tuning of Qwen 2.5 Instruct on more than 14,000 optimized QAOA/VQE/ADAPT-VQE circuits in OpenQASM 3.0, covering 12 graph problems.
  - Metrics: syntactic correctness, expectation-value gap, and relative entropy.
  - Claims to outperform several SOTA LLMs and to give better initial parameters than random.
  - Exact numbers were in the truncated part of the page and were not retrieved.
  - This is not an inference-time agent. It supplied the dataset for QUASAR.
  - Sources: [arXiv 2504.11109v2](https://arxiv.org/html/2504.11109v2), [QCE'25 listing](https://benyucong.github.io/publication/2025-04-15-Agent-Q)
- **Quantum Verifiable Rewards for post-training the Qiskit Code Assistant (arXiv 2508.20907v1; Dupuis, Kremer, Faro, Cruz-Benito, Tiwari, Mroueh; IBM).**
  - Training pipeline: DPO on execution-labelled preference pairs, then GRPO whose reward is the unit-test pass rate on a "quantum processor or simulator". There is also a 0.1-weight formatting reward.
  - Greedy results (QHE / QHE-hard):
    - Qwen2.5-Coder-14B baseline: 39.73% / 18.54%
    - Qiskit-Instruct: 45.03% / 22.51%
    - +DPO: 50.33% / 26.49%
    - +DPO+GRPO: 45.69% / 28.48%
  - So GRPO helped the hard split but hurt the main split relative to DPO alone.
  - No specific QPU is named for the reward. QHE evaluation used simulators only, and about 10% of problems needed runtime access.
  - Source: [arXiv 2508.20907v1](https://arxiv.org/html/2508.20907v1)

**LLM-in-the-loop circuit/ansatz architecture search**

- **"Discovering state-of-the-art quantum circuits with large language models" (arXiv 2610.22367v1; Gu (Harvard; Anthropic STEM Fellows), Kemeny (Anthropic), Yelin, Lukin).**
  - Method: OpenEvolve evolutionary search. The paper says a model named "Claude Mythos 5" proposes Python circuit-builder programs, and an independent programmatic evaluator scores them. The evaluator uses a classically simulable "kickmix" reversible-circuit model and checks full-state correctness (outputs, inputs, clean ancillas, exact phase) on 10^5 to 2×10^7 sampled inputs.
  - A MAP-Elites archive spans the Toffoli-qubit plane. The agent can run trial evaluations, query a classical oracle and spawn subagents.
  - Results by TQ-cost (Toffoli count × peak logical qubits) vs published constructions:

    | Task | TQ gain |
    |---|---|
    | Reed-Solomon DQI decoder | 12× |
    | HHL rotation angle | 32× |
    | Coulomb potential | 9.9× |
    | Fixed-point Gaussian | 39× |
    | Fe2S2 alias-Select | 4.1× |
    | Nonabelian lattice gauge | 7.7× |

  - 7 of 8 tasks reduce both Toffolis and qubits.
  - This is fault-tolerant / logical-level work. There is no coupling map, no CNOT/depth metric and no Qiskit comparison.
  - Source: [arXiv 2610.22367v1](https://arxiv.org/html/2610.22367v1)
- **"An LLM System for Autonomous Variational Quantum Circuit Design" (arXiv 2606.13380v1; Sakka, Mizukami, Mitarai, Univ. of Osaka).**
  - Seven-component loop over 15 trials:
    - roles split across o3-deep-research, GPT-5, GPT-5-mini and GPT-5-nano;
    - RAG over 2,785 quant-ph papers plus docs for 385 PennyLane classes;
    - static checks plus a dynamic dummy-data run, with up to 3 fix retries;
    - PennyLane lightning statevector simulation and PySCF.
  - QML feature map at 10 qubits: MNIST 0.9772, F-MNIST 0.8880, CIFAR-10 0.5450. Best quantum baseline (YZCX): 0.9727 / 0.8778 / 0.4753. RBF kernel: 0.9765 / 0.8864 / 0.5669.
  - VQE: best mean error 6.4×10^-3 Ha, above the 1.6×10^-3 chemical-accuracy threshold. Beat Particle U1/U2, lost to GateFabric, and was competitive with UCCSD.
  - Ablation: the exploration stage raised trial-1 accuracy from 0.8567 to 0.9562.
  - No one-shot LLM baseline.
  - Source: [arXiv 2606.13380v1](https://arxiv.org/html/2606.13380v1)
- **"AI Agents for Variational Quantum Circuit Design" (arXiv 2602.19387, 24 Feb 2026; Knipfer et al., Univ. of Alabama).**
  - Single-agent ORCHESTRAL AI loop with Claude 3.7 Sonnet or Llama 3.3 70B. The agent writes PennyLane QNodes and calls training tools on default.qubit.
  - Best Simple-QNN regression RMSE: 0.0326 (Claude, after retraining; the appendix table lists 0.0359) and 0.021 (Llama). Claude's iteration-1 design had RMSE 0.0465 with 5 params.
  - Lie-EQGNN AUC is about 0.734.
  - No numeric one-shot or human baseline.
  - Source: [arXiv 2602.19387](https://arxiv.org/html/2602.19387)
- **"Quantum circuit generation via test-time learning with LLMs" (arXiv 2602.03466v3, 10 Feb 2026; Macarone-Palmieri, Lo Franco, Palermo).**
  - GPT-5.1/5.2 edit gate lists, and a simulator scores them by Meyer-Wallach entanglement. Memory/cheatsheet plus score-difference feedback plus restart-from-best.
  - At 25 qubits with feedback, some runs went from about 0.2 to 0.92-0.98 within 3 queries. Others stalled at 0.77 and 0.52.
  - A random-edit hill-climbing baseline with a 45-evaluation budget never exceeded about 0.16.
  - Without feedback at 20 qubits: about 10% success for Q > 0.8.
  - Source: [arXiv 2602.03466v3](https://arxiv.org/pdf/2602.03466v3)
- **"Programming Quantum Circuit Parameters with LLMs" (arXiv 2611.17246v1, posted 2026-11-13; de Souza Farias et al.).**
  - A frozen LLM outputs full parameter vectors, optionally with iterative energy feedback.
  - On general random Hamiltonians it has larger energy errors than Adam, and feedback gives "limited improvement". It is promising on structured Hamiltonians.
  - Direct LLM energy predictions can fall below the spectral lower bound.
  - The abstract gives no numbers.
  - Source: [arXiv 2611.17246](https://arxiv.org/abs/2611.17246)
- **QAOA-GPT (arXiv 2504.16350v1, 23 Apr 2025; Tyagin, Farag, Sherbert, Shirali, Alexeev, Safro).**
  - A GPT-style model trained on adaptive-QAOA data synthesizes QAOA circuits for QUBO/MaxCut. It is a trained generative model, not a tool-using agent.
  - The abstract gives no quantitative results.
  - Follow-up: "Extending QAOA-GPT to Higher-Order Quantum Optimization Problems", arXiv 2511.07391.
  - Sources: [arXiv 2504.16350](https://arxiv.org/abs/2504.16350), [arXiv 2511.07391](https://arxiv.org/html/2511.07391v1)

**One-shot benchmarks that act as the no-feedback reference**

- **QuanBench (arXiv 2510.16779v1; Kyushu Univ.).**
  - 44 tasks on Qiskit 0.46.0.
  - Pass@1 at T=0.8: GPT-4.1 35%, DeepSeek-R1 38%, Claude 3.7 35%, Gemini 2.5 Flash 38%, CodeLlama-7B 4%.
  - Best Pass@5: 50% (R1, Gemini 2.5 Flash).
  - Average process fidelity about 47-52% for frontier models.
  - Source: [arXiv 2510.16779v1](https://arxiv.org/html/2510.16779v1)

### Inferences
- The best-documented gain from feedback is about +16.5 pp pass@1 for the top model on QHE (68.9% to 85.4%, 5 repairs), with most of it from the first repair (+11.9 pp). This matches QCoder's finding that the 1-to-2-iteration step dominates. So a 1-3-round repair budget probably captures most of the benefit.
- RAG over docs alone is not a reliable lever for frontier models (mixed in 2603.22184). Execution feedback is.
- RL with simulator-verified rewards (QUASAR, IBM QVR) mostly raises validity and distribution-matching. Even so, the best "high-quality circuit" rate stays low (QUASAR HQCR 17-27%). Syntactic validity near 100% does not mean correct circuits.
- Search-style agentic loops with a strong programmatic verifier (2610.22367) give the strongest "beats human SOTA" results. They only work where correctness and cost can be checked cheaply and exactly.

### Gaps
- No exact numeric table for QAgent's one-shot vs agent comparison was available in the text (figures only).
- Agent-Q's numeric results were in a truncated part of the page.
- No primary source was found for a paper literally titled "LLM agents for quantum" or for a "GPT-4 quantum circuit optimization" study. Not verified this session: PennyCoder/PennyLang, QHackBench, GQE (Generative Quantum Eigensolver, arXiv 2401.09253), k-agents (2412.07978), and the Qiskit Code Assistant paper (2405.19495, which was found but not fetched).
- The review 2603.16216 could not be read (rate limited), so its taxonomy and counts are missing.

## Q2. Do any evaluate on real hardware or with device noise models / coupling maps? What metrics?

### Takeaway
Almost none of the LLM papers evaluate on real hardware, noise models or coupling maps. Every LLM system fetched here reports correctness on ideal statevector/QASM simulators or unit tests. The closest to hardware-awareness are QCoder's gate-set and depth-limit constraints and IBM's QVR, whose reward may come from a QPU. Hardware metrics (2Q count after routing, ESP, device fidelity) come from the non-LLM transpiler baselines, not the LLM papers.

### Cited Findings
- **QAgent:** Qiskit local simulation only. No noise, coupling-map or hardware evaluation. Metrics are only pass@k (syntax plus functional), with no depth, 2Q count or fidelity — [arXiv 2508.20134v1](https://arxiv.org/html/2508.20134v1)
- **QUASAR:** ideal simulation only. No noise model or coupling map. Gate count and depth are not reported — [arXiv 2510.00967v1](https://arxiv.org/html/2510.00967v1)
- **Agent-Q:** optimization used analytic, error-free probabilities — [arXiv 2504.11109v2](https://arxiv.org/html/2504.11109v2)
- **QCoder:** enforces a supported gate set and a circuit-depth limit (framed as NISQ-relevant) plus state fidelity, using a simulator. The authors say "a real quantum computer could replace it" but did not do so. "Unsupported gate" is treated as the most critical violation — [arXiv 2510.26101v2](https://arxiv.org/html/2510.26101v2)
- **IBM Quantum Verifiable Rewards:** the GRPO reward is unit-test pass rate "on a quantum processor or simulator", but no QPU is named and evaluation was simulator-only. Example code references ibm_fez, FakeKyiv and FakeLimaV2. No QPU metrics (noise, fidelity) are reported — [arXiv 2508.20907v1](https://arxiv.org/html/2508.20907v1)
- **2606.13380 (Osaka):** "no transpiler, noise model, coupling map, or real-hardware execution". The authors list noisy and device-specific design as future work — [arXiv 2606.13380v1](https://arxiv.org/html/2606.13380v1)
- **2602.19387 (Alabama):** "restricted to simulated QNNs". No 2Q count or fidelity, and depth only for one architecture (1659) — [arXiv 2602.19387](https://arxiv.org/html/2602.19387)
- **2610.22367 (Harvard/Anthropic):** metrics are Toffoli count and peak logical qubits. The paper explicitly does not report T-count, CNOT count or depth, and does no coupling-map analysis — [arXiv 2610.22367v1](https://arxiv.org/html/2610.22367v1)
- **2602.03466:** motivates the {CNOT, H, RY} gate set as hardware-friendly but does no noise or hardware evaluation — [arXiv 2602.03466v3](https://arxiv.org/pdf/2602.03466v3)
- **QuanBench:** uses process fidelity |Tr(U_ref† U_gen)/d|², which is ideal unitary equivalence, not device fidelity — [arXiv 2510.16779v1](https://arxiv.org/html/2510.16779v1)

### Inferences
- An evaluation that transpiles LLM output to a real coupling map and reports post-routing 2Q count, depth and ESP, or runs on hardware, would fill a clear gap in this literature. I found no LLM-agent paper doing this.
- "Hardware-ready" claims in the LLM literature in practice mean "parses and is functionally correct in ideal simulation", sometimes plus a gate-set or depth cap.

### Gaps
- Could not verify whether any 2025-2026 QCE paper runs LLM-generated circuits on IBM/IonQ hardware. None surfaced in searches.

## Q3. Documented failure modes specific to circuit design

### Takeaway
Documented failures cluster into four groups: algorithm-structure errors (wrong oracle, wrong controlled-U power schedule, misplaced H), exact-amplitude errors (W-state angles), qubit-count/register errors, and API/gate-set errors (deprecated `cu1`, undefined `mcx`, `.initialize()` on restricted gate sets, outdated `qiskit.aqua`). Several conventions named in the brief (bit ordering, QFT swaps, factor-of-2 RZZ/RX angles in QAOA, Grover iteration count, ignoring connectivity) were not explicitly documented in any primary source I read.

### Cited Findings
- **QAgent, phase estimation:** IQFT arity mismatch, wrong controlled-U repetition schedule (e.g., 1, 2, 3, 6 instead of 1, 2, 4, 8), and control/target swaps.
- **QAgent, W-state:** approximate or random rotation angles that break the exact amplitude ratios.
- **QAgent, other:** undefined MCX gate causing a syntax error (Grover), outdated `qiskit.aqua` dependency, wrong tool or tool parameters, ambiguous qubit specification, and errors copied from few-shot examples that reflection does not fix.
- Source for the three QAgent items above: [arXiv 2508.20134v1](https://arxiv.org/html/2508.20134v1)
- **QuanBench categories, from most to least frequent:**
  1. Semantic logic deviations (improperly built Grover oracles, missing gates).
  2. Structural errors (the same qubit as control and target in `cx`, invalid qubit indexing).
  3. Gate overuse or misuse (extra gates, a misplaced Hadamard in Grover).
  4. Deprecated gate APIs (`cu1`, used by all models except Gemini 2.5 and the DeepSeek models).
  - QuanBench mentions qubit ordering only as a cause of fidelity differences that don't change outputs. It does not categorize QFT swaps, Grover iteration count or angle errors — [arXiv 2510.16779v1](https://arxiv.org/html/2510.16779v1)
- **QCoder, single-attempt error split:**

  | Model | Runtime error | Depth violation | Wrong output |
  |---|---|---|---|
  | o3 | 0% | 1.72% | 18.97% |
  | GPT-4o-mini | 17.24% | 5.17% | 53.45% |
  | Humans (avg) | 27.40% | 10.03% | 24.69% |

  - Also: use of unsupported `.initialize()` and missing `import math`.
  - Source: [arXiv 2510.26101v2](https://arxiv.org/html/2510.26101v2)
- **QUASAR:** wrong qubit counts (a 9-qubit request produced a 1-qubit register), suboptimal parameters, and possible reward hacking through ancillary qubits. Warm-start quality is worse than a classical WarmStartQAOAOptimizer (mean f-value 0.16 vs 0.007 on QUBO; 0.2356 vs 0.0656 on HUBO) — [arXiv 2510.00967v1](https://arxiv.org/html/2510.00967v1)
- **IBM QVR:** code can get a high reward while wrong. Examples: an estimator call with an empty circuit, and a reward of 0.8 with an incorrect ZNE-enabling method — [arXiv 2508.20907v1](https://arxiv.org/html/2508.20907v1)
- **2602.19387:**
  - weight-shape errors in `StronglyEntanglingLayers`;
  - deprecated PennyLane measurement semantics (9 failed tool calls);
  - early stopping and iteration miscounting;
  - exploration collapse;
  - lost-in-the-middle;
  - not noticing that final entangling/rotation layers don't affect the measured output.
  - Source: [arXiv 2602.19387](https://arxiv.org/html/2602.19387)
- **2606.13380:** particle-number, spin and symmetry constraints were not consistently met when given only as text instructions. Accuracy degrades at stretched geometries — [arXiv 2606.13380v1](https://arxiv.org/html/2606.13380v1)
- **2602.03466:** padding with random CNOTs, gate-budget overruns (over 60% of queries wasted for small models), plateaus, and disconnected circuits — [arXiv 2602.03466v3](https://arxiv.org/pdf/2602.03466v3)
- **2610.22367:** candidates often fail validation first (e.g., an ancilla not returned to zero) and need feedback repair. Progress is non-monotonic — [arXiv 2610.22367v1](https://arxiv.org/html/2610.22367v1)
- **2611.17246:** energy predictions violate spectral bounds, and the LLM fails to identify the algorithm while still predicting outcomes — [arXiv 2611.17246](https://arxiv.org/abs/2611.17246)
- **2603.22184:** timeouts from unbounded loops or randomized search, a sharp drop on "advanced" QHE tasks (about 40% for top OpenAI/Claude, about 20% for Gemini), and possible benchmark leakage — [arXiv 2603.22184](https://arxiv.org/pdf/2603.22184)

### Inferences
- The QAgent phase-estimation schedule error (1, 2, 3, 6 vs 1, 2, 4, 8) and the W-state angle error are exactly the "convention / exact-arithmetic" class the brief names. They are documented as such. The brief's other named classes (endianness, QFT final swaps, RZZ θ vs θ/2 in QAOA cost layers, Grover ⌊π/4·√(N/M)⌋ iterations) stay undocumented as categorized failure modes in the papers read here.
- My own note, not from a source: Qiskit's RZZ(θ) = exp(-iθ Z⊗Z/2) convention makes factor-of-2 QAOA angle errors plausible. A new evaluation that tests these classes directly would add to the literature.
- None of the papers report "ignoring connectivity" as a failure, because none evaluates against a coupling map.

### Gaps
- I found no primary source that quantifies bit-ordering, QFT-swap, RZZ/RX factor-of-2 or Grover-iteration-count errors in LLM-generated circuits.

## Q4. Non-LLM baselines (what "competitive" means) and IBM Qiskit Code Assistant / AI transpiler documentation

### Takeaway
The practical bar for hardware-ready circuits is Qiskit's preset pass manager at optimization level 3 (SABRE routing). IBM's RL-based AI transpiler passes beat it on 2Q depth by about 11-16% in IBM's own small tutorial, at the cost of more total gates and slower runtime. The blog claims 24-42% 2Q-count reductions on larger heavy-hex circuits. For fault-tolerant T-count, AlphaTensor-Quantum is the reference RL baseline. For code generation, the fine-tuned Qiskit Code Assistant (Granite-20B) scores about 46.5% on Qiskit-HumanEval, which frontier general-purpose LLMs now exceed even zero-shot.

### Cited Findings
- **IBM RL synthesis/routing (Kremer, Villar, Paik, Duran, Faro, Cruz-Benito; arXiv 2405.13196, v1 21 May 2024, v2 26 Feb 2025).**
  - Near-optimal synthesis of Linear Function, Clifford and Permutation circuits up to 9, 11 and 65 qubits, respecting native gate sets and connectivity.
  - "Orders of magnitude faster" than SAT solvers.
  - Routing up to 133 qubits with "significant reductions" in 2Q depth and count vs SABRE. The abstract gives no percentages.
  - Source: [arXiv 2405.13196](https://arxiv.org/abs/2405.13196)
- **IBM blog "AI transpiler passes" (28 May 2024).**
  - Combining AI passes with heuristic passes cut 2Q gate counts "by an average of 42 percent". Performance gains are "not guaranteed".
  - Passes: AIRouting, AICliffordSynthesis (up to 9 qubits), AILinearFunctionSynthesis (up to 10), AIPermutationSynthesis (65/33/27 qubits).
  - Source: [IBM blog](https://ibm.com/quantum/blog/ai-transpiler-passes)
- **IBM AI transpiler tutorial (current docs).**
  - It quotes an average 24% reduction in 2Q gate count and 36% in depth for circuits of 100+ qubits on heavy-hex, cited from the blog. Note the blog's own headline figure is 42% for 2Q gates.
  - Its own benchmarks vs the default pass manager (L3/SABRE):

    | Benchmark | Default 2Q depth | AI 2Q depth | 2Q depth change | Total gates | Time |
    |---|---|---|---|---|---|
    | 20 random circuits, 6-25 qubits | 33.0 | 26.4 | +15.8% ± 17.6% better | AI −9.0% worse | 0.0 s vs 0.2 s |
    | 25 circuits, 26-50 qubits | 217.4 | 191.0 | +10.9% better | AI −16.4% worse | 0.1 s vs 3.5 s |

  - Mirror-circuit fidelity:
    - 10 qubits, noisy Aer: default 0.8460 vs AI 0.8121, so the default won.
    - 26 qubits, hardware: 0.0005 vs 0.0050, both near the noise floor.
  - Caveats: SABRE matches or beats AI on some circuits, and AI synthesis is "only available for certain coupling maps".
  - Requires Qiskit SDK v2.0+ and `qiskit-ibm-transpiler[ai-local-mode]`, called via `generate_ai_pass_manager(optimization_level=1, ai_optimization_level=3, ...)`.
  - Source: [IBM Quantum docs tutorial](https://quantum.cloud.ibm.com/docs/tutorials/ai-transpiler-introduction)
- **AlphaTensor-Quantum (Ruiz, Laakkonen, Bausch, ..., Kohli; arXiv 2402.14396, v1 22 Feb 2024, v2 5 Mar 2024).**
  - Deep RL on the T-count/tensor-decomposition equivalence. It "outperforms the existing methods for T-count optimization on a set of arithmetic benchmarks", with or without gadgets.
  - It finds a Karatsuba-like finite-field multiplication and "finds the best human-designed solutions" (matches rather than beats) for Shor arithmetic and chemistry.
  - The abstract gives no percentages, and the arXiv page lists no journal.
  - Source: [arXiv 2402.14396](https://arxiv.org/abs/2402.14396)
- **Benchpress (Nation et al.; arXiv 2409.08844v2, 16 Feb 2025; Nature Computational Science, DOI 10.1038/s43588-025-00792-y).**
  - Over 1000 tests, circuits up to 930 qubits and O(10^6) 2Q gates, across 7 SDKs.
  - The abstract does not give per-SDK numbers.
  - Source: [arXiv 2409.08844](https://arxiv.org/abs/2409.08844)
- **Qiskit SDK paper (Javadi-Abhari et al.; arXiv 2405.08810v3, 19 Jun 2024).** Describes the transpiler architecture. The abstract has no performance figures — [arXiv 2405.08810](https://arxiv.org/abs/2405.08810)
- **Qiskit Code Assistant.**
  - Fine-tuned Granite-20B: 46.53% on Qiskit-HumanEval, per 2603.22184 — [arXiv 2603.22184](https://arxiv.org/pdf/2603.22184)
  - IBM's later post-trained Qwen2.5-14B-based Qiskit-Instruct-DPO reaches 50.33% QHE greedy — [arXiv 2508.20907v1](https://arxiv.org/html/2508.20907v1)
  - Original paper: [arXiv 2405.19495](https://arxiv.org/pdf/2405.19495) (not fetched). Docs: [IBM docs](https://docs.quantum.ibm.com/guides/qiskit-code-assistant) (not fetched).

### Inferences
- A fair "competitive" claim for LLM-designed circuits on NISQ hardware should transpile both the LLM circuit and a textbook/Qiskit-library reference with `generate_preset_pass_manager(optimization_level=3, backend=...)`, and ideally also with the AI pass manager. Then compare post-routing 2Q count, 2Q depth and ESP or noisy fidelity.
- IBM's own tutorial shows AI passes trading total gate count for depth and sometimes losing on noisy fidelity. So "competitive" should be measured on a fidelity proxy, not one structural metric.
- Frontier zero-shot LLMs (about 69% QHE) already beat the specialized Qiskit Code Assistant (about 46.5%), and agentic repair reaches about 85%. Code-level correctness is no longer the bottleneck. Hardware-level quality is unmeasured.

### Gaps
- Not retrieved: the per-SDK Benchpress numbers, the exact SABRE-vs-RL percentages from the body of 2405.13196, and the AlphaTensor-Quantum T-count numbers.
- I did not verify the AlphaZero-style ZX-calculus RL circuit optimization paper or any "RL circuit synthesis" beyond IBM's.
- Qiskit Code Assistant availability and model version as of Nov 2026 were not checked in the docs.
