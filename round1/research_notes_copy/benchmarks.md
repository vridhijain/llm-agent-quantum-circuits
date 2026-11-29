# Benchmarks and reported results for LLMs / LLM coding agents generating quantum code and circuits (2023 to Nov 2026)

Scope note: numbers come from primary arXiv pages (abs/HTML/PDF, fetched 2026-11-25) and two cloned GitHub repos. Several 2026 papers name models released after my training cutoff (e.g. "GPT-6 Astra", "Claude Fable 5.1", "Gemini 3.6 Flash", "Muse-Glimmer-30B"). I report them exactly as each paper names them and could not check them independently. All WebFetch results are model-extracted summaries of the page, so a few table values should be spot-checked against the PDF before publication. Where a fetch flagged an inconsistency inside a paper, I note it.

## Q1. Qiskit HumanEval (IBM) and successors: task counts, difficulty split, best pass@1

### Takeaway
Qiskit HumanEval is the de facto standard. It started at 101 tasks (54 basic / 45 intermediate / 2 difficult) in the v1 paper and is now 151 tasks (79 / 67 / 5) in the repo, with a "Hard" variant that drops imports and signatures. Pass@1 went from 46.5% (Granite-8B-Code-QK, 2024) to roughly 98.7% Standard and 63.8% Hard (GPT-6 Astra, Oct 2026 audit). The Standard set is now close to saturated; the Hard set still has headroom.

### Cited Findings
**Original paper (arXiv 2406.14712, v1 only, submitted 2024-06-20).** Authors: Vishwakarma, Harkins, Golecha, Bajpe, Dupuis, Buratti, Kremer, Faro, Puri, Cruz-Benito (IBM). — [arXiv abs](https://arxiv.org/abs/2406.14712)
- 101 tasks when drafted (the paper says the public release would have 150). Split: 54 basic, 45 intermediate, 2 difficult. Compatible with Qiskit ≥1.0. Each task has a prompt, a canonical solution, a `check(candidate)` unit test and a difficulty label. Scoring is pass@1 with greedy decoding. — [arXiv PDF v1](https://arxiv.org/pdf/2406.14712v1)
- Pass@1, HumanEval (HE) vs Qiskit HumanEval (QHE) — [arXiv PDF v1](https://arxiv.org/pdf/2406.14712v1):

  | Model | HE | QHE |
  |---|---|---|
  | CodeLlama-34B-Python | 52.43% | 26.73% |
  | DeepSeek-Coder-33B-base | 49.39% | 39.6% |
  | StarCoder2-15B | 45.12% | 37.62% |
  | CodeGemma-7B | 42.68% | 24.75% |
  | Granite-8B-Code-base | 39.02% | 28.71% |
  | Granite-8B-Code-QK (Qiskit-tuned) | 38.41% | **46.53%** |

- Per-difficulty pass counts: Granite-8B-QK solved 32/54 basic, 15/45 intermediate, 0/2 difficult. The paper says "no model is currently able to pass either of the 2 difficult tests." — [arXiv PDF v1](https://arxiv.org/pdf/2406.14712v1)
- The paper describes a dual environment (Aer simulation plus Qiskit Runtime on IBM hardware) but reports no separate hardware results. It gives no error taxonomy. — [arXiv PDF v1](https://arxiv.org/pdf/2406.14712v1)
- Companion training paper: Qiskit Code Assistant (arXiv 2405.19495). — [arXiv](https://arxiv.org/pdf/2405.19495)

**Repo today (qiskit-community/qiskit-human-eval, HEAD 555f329, commit dated 2026-10-08).**
- README: "151 Qiskit problems written by human Qiskit advocates". There are two files, `dataset_qiskit_test_human_eval.json` and `dataset_qiskit_test_human_eval_hard.json`. The Hard prompts give only the problem statement and function name, with no imports or signature. — [GitHub](https://github.com/qiskit-community/qiskit-human-eval)
- Counted from the raw JSON: 151 tasks in each file, same task IDs. Difficulty split is 79 basic / 67 intermediate / 5 difficult. (See the Q4 commands.)
- `requirements.txt` now pins qiskit==2.4.2, qiskit-aer==0.17.0, qiskit-ibm-runtime==0.45.0 and qiskit-ibm-transpiler==0.11.0. The dataset has been migrated across Qiskit versions since the 2024 paper (Qiskit ≥1.0). — [GitHub](https://github.com/qiskit-community/qiskit-human-eval)
- The Standard and Hard versions are not always the same task. For example, task 15 in Standard runs on "the Aer simulator as backend", while Hard runs on "the fake noisy backend FakeBelemV2". (Read directly from the raw JSON.)

**Later results on Qiskit HumanEval:**
- QSpark (Kheiri, Aamir, Miranskyy, Ding; arXiv 2507.12642 v2) fine-tuned Qwen2.5-Coder-32B on 522 Qiskit tasks with Qiskit 2.0.0. QHE pass@1: ORPO 56.29%, GRPO 49.00%. The GRPO reward is 0.7×unit-test pass + 0.2×circuit-depth penalty + 0.1×qubit-count penalty. Both variants solve 0/5 advanced tasks. Caveat: the baselines are on 101 tasks and QSpark on 151, so the comparison is not like-for-like. The fetch also flagged an abstract/table mismatch on GRPO intermediate (41/68 vs 32/68). The authors had no official eval script and wrote their own. — [arXiv 2507.12642v2](https://arxiv.org/html/2507.12642v2)
- "Revisiting Quantum Code Generation: Where Should Domain Knowledge Live?" (Novo et al., arXiv 2603.22184 v1, 2026-03-23). Fine-tuned baseline ≈47%. General-purpose LLMs reach 60–65% zero-shot or with RAG. The strongest model with an iterative execution-feedback agent reaches up to 85% pass@1. The abstract page does not name the models. — [arXiv 2603.22184](https://arxiv.org/abs/2603.22184)
- Audit paper "Benchmarking the Quantum Leap: Auditing LLM Evaluation for Quantum Code Generation" (Seefried, Ghosh, Afrose, Stapleton, Layton Ortega, Humble, Ghosal; ORNL; arXiv 2610.28678 v1, 2026-10-20). Pass@1 with 95% task-bootstrap CIs, Standard / Hard — [arXiv HTML](https://arxiv.org/html/2610.28678), [abs](https://arxiv.org/abs/2610.28678):

  | Model (as named in paper) | Standard | Hard |
  |---|---|---|
  | GPT-6 Astra | 98.7 [96.7–100] | 63.8 [56.4–71.0] |
  | Gemini 3.1 Pro Preview | 97.6 | 58.1 |
  | Muse-Glimmer-30B | 95.1 | 28.3 |
  | Claude Opus 4.6 | 71.7 | 44.1 |
  | Claude Fable 5.1 | 70.7 | 56.0 |
  | Mistral-Qiskit | 67.2 | 23.4 |
  | Gemma-3-4B | 65.2 | 0.1 |
  | Gemini 3.6 Flash | 64.0 | 40.8 |
  | Gemini 3 Flash | 62.8 | 32.6 |
  | Qwen-Qiskit | 53.8 | 22.3 |
  | GPT-5 | 46.5 | 24.1 |
  | Quantum RAG | 41.3 | 8.5 |
  | Granite-Qiskit | 20.5 | 11.4 |
  | Mistral-7B | 9.4 | 0.4 |
  | LLaMA-3.1-8B | 5.7 | 0.1 |

- The same audit finds that GPT-5's low scores come mostly from empty outputs: 41.9% of Standard and 53.0% of Hard samples were empty. — [arXiv 2610.28678](https://arxiv.org/pdf/2610.28678)

### Inferences
- The Standard-to-Hard drop is large for every model: about 35 points for the best model, and Gemma-3-4B falls from 65% to 0.1%. Much of Standard success comes from the supplied imports and signatures, which act as API scaffolding, rather than from writing quantum code unaided.
- Agentic execution feedback (about 85%) beats Qiskit-specific fine-tuning (about 47–56%) on the same benchmark. That supports a "no training, agent-only" project scope.
- Reported numbers depend on the dataset version (101 vs 151 tasks; Qiskit 1.x vs 2.x). Any comparison has to pin the version.

### Gaps
- I found no standalone IBM paper on the "Hard" variant. Its numbers come from third parties such as the ORNL audit.
- I could not get exact model names for the 85% agentic result in 2603.22184 (abstract page only).
- The IBM Qiskit Code Assistant docs page I fetched gives no model scores.

## Q2. QCircuitNet / QCircuitBench (arXiv 2410.07961): task design, verification, results

### Takeaway
QCircuitNet was renamed QCircuitBench in v2/v3 and accepted at NeurIPS 2025 (Datasets & Benchmarks). It covers oracle construction, algorithm design with a black-box oracle, and random-circuit synthesis, all in OpenQASM 3 / Qiskit. Verification is functional and simulator-only (AerSimulator test cases, state fidelity for random circuits), plus gate-count, shot and time ratios against the ground truth. There is no coupling map, native-gate or noise testing. Its 28-task Harbor subset gives the cleanest agentic number I found: a Codex agent with gpt-5.2-codex scores 60.9% ± 3.5% over 3 trials.

### Cited Findings
- Versions: v1 titled "QCircuitNet: A Large-Scale Hierarchical Dataset for Quantum Algorithm Design"; v2/v3 titled "QCircuitBench: A Large-Scale Dataset for Benchmarking Quantum Algorithm Design". — [v1](https://arxiv.org/html/2410.07961v1), [v3](https://arxiv.org/html/2410.07961v3)
- Venue: NeurIPS 2025 poster. The repo citation reads "The Thirty-ninth Annual Conference on Neural Information Processing Systems Datasets and Benchmarks Track". Authors: Rui Yang, Ziruo Wang, Yuntian Gu, Yitao Liang, Tongyang Li. — [NeurIPS](https://neurips.cc/virtual/2025/poster/121681), [GitHub](https://github.com/EstelYang/QCircuitNet_Dataset)
- Task design (v3): Task I is oracle construction (BV, DJ, diffusion operator, Grover, Simon, generalized Simon). Task II is algorithm design with the oracle supplied as an `Oracle` gate in `oracle.inc` (adds GHZ, W state, RNG, swap test, QPE, QFT, and more). Task III is random circuit synthesis over Clifford {H,S,CNOT} and universal {H,S,T,CNOT} gate sets. Qubit counts are kept small for hardware and simulation scale. Large composite gates, e.g. a 14-qubit MCX that would be about 45,060 QASM lines, are supplied in `customgates.inc` instead of being generated. — [arXiv v3](https://arxiv.org/html/2410.07961v3)
- Verification (v3): a syntax check where a grammar error scores -1, then functional test cases on Qiskit AerSimulator. The score in [0,1] is the test-case success rate, and averages can go negative. Hardware noise is not modeled. — [arXiv v3](https://arxiv.org/html/2410.07961v3)
- Headline numbers (v3, average verification score, 5-shot). Algorithm design: GPT-4o -0.4167, GPT-3.5 -0.4328, LLaMA-3-8B -0.6155, Phi-3 -0.7516, Mistral-7B -0.7668. Oracle construction: GPT-4o -0.2819, GPT-3.5 -0.3149, LLaMA-3 -0.5092, Mistral -0.5942, Phi-3 -0.7855. — [arXiv v3](https://arxiv.org/html/2410.07961v3)
- Fine-tuning LLaMA-3-8B (LoRA) on oracle construction raised BLEU from 39.59 to 46.27 but lowered verification from -0.4327 to -0.5347. Higher text similarity did not mean more correct circuits. — [arXiv v3](https://arxiv.org/html/2410.07961v3)
- Failure modes named: GPT-4o one-shot uses OpenQASM 3 features or namespaces that Qiskit's importer does not support (improves at 5-shot). LLaMA-3 applies CX to every qubit in the BV oracle. High-BLEU outputs are often wrong, e.g. swap test. QPE, QFT and Grover are hardest. There are signs of tutorial memorization, with Qiskit-style code scoring differently from gate-level QASM. — [arXiv v3](https://arxiv.org/html/2410.07961v3)
- Repo (HEAD bdeb8c4, dated 2026-05-06): 59,423 files and 16,589 `.qasm` files. Random_Circuits holds 1,155 Clifford and 5,745 universal QASM instances on 2–12 qubits. `benchmark_subset/` has 28 tasks, and `task_difficulty.json` labels them 8 easy, 12 medium, 8 hard. A `Cirq_Version/` port exists. — [GitHub](https://github.com/EstelYang/QCircuitNet_Dataset) (my counts, commands in Q4)
- Each verification script returns `gate_count_ratio` (model vs ground-truth `sum(circuit.count_ops().values())`, not transpiled to a device), `shot_ratio` and `time_ratio`. Random-circuit tasks score `min(state_fidelity + 1e-3, 1.0)` against the target statevector. — [GitHub, benchmark_subset/clifford_1 verification](https://github.com/EstelYang/QCircuitNet_Dataset)
- Agentic Harbor adapter (`qcircuitbench_results/README.md`): Codex-0.76.0 agent with openai/gpt-5.2-codex on the 28-task subset, 3 trials. Original harness scores 56.1%, 64.3% and 62.3% (mean 60.9% ± 3.5%, about 17.05/28). The Harbor harness mean is 61.9% ± 3.6%. Caveat: `config.yaml` lists `openai/gpt-5.2`, while the README says gpt-5.2-codex. — [GitHub](https://github.com/EstelYang/QCircuitNet_Dataset/tree/main/qcircuitbench_results)
- Per-task agent scores from `results_collection/result_original_trial{1,2,3}.json` (my parse):
  - Scored 1.0 on all 3 trials: BV, BV-oracle, DJ, DJ-oracle, data encoding, diffusion operator, GHZ, Grover oracle, RNG, EfficientSU2, Clifford-2, universal-1.
  - Scored 0 on all 3 trials: swap test, generalized Simon (multi) and its oracle, QFT, W state, Shor. QAE scored 0 in the 2 trials with a recorded score. QPE scored ≤0.03 and Grover algorithm 0.11.
  - Mean by difficulty label across 3 trials: easy 0.696. I did not compute medium or hard.

### Inferences
- Even a 2026 frontier coding agent gets 0 on QFT, W state and swap test, which are textbook tasks. That suggests failures are often about interface or format details: register ordering, the required `run_and_analyze` post-processing signature, and banned constructs like creating your own backend. The paper's own easy/medium/hard labels do not track agent difficulty well.
- QCircuitBench's "efficiency" metrics (gate count, shots, runtime) are the closest it gets to resource awareness, but they are measured on an idealized simulator and logical gate set.

### Gaps
- Exact instance totals for Tasks I and II as defined in the paper: the datasheet and tables disagree (5 vs 6 oracle algorithms, 10 vs 12 design algorithms).
- I did not compute medium- and hard-tier means, or rerun anything.

## Q3. Other benchmarks (2025–2026): QuanBench, QuanBench+, QHackBench, QCoder, Qiskit QuantumKatas, QuantumBenchEval, StabilizerBench, others

### Takeaway
Since 2025, nine other benchmarks or evaluation frameworks have appeared. Only QCoder enforces a hardware-flavored constraint (unsupported gates after transpilation, plus a depth limit), and StabilizerBench mentions qubit routing. None evaluates noise, real-device execution or coupling-map-aware cost as a primary metric. Typical headline numbers: about 38–60% pass@1 single-shot, 65–85% with execution-feedback loops.

### Cited Findings
**QuanBench (arXiv 2510.16779 v1, 2025-10-19; Guo, Wang, Zhao, Kyushu University)** — [arXiv](https://arxiv.org/html/2510.16779v1)
- 44 tasks in the paper: 32 algorithm, 6 state preparation, 5 gate decomposition, 1 QML. The current stage has 117 tasks: 64 / 24 / 14 / 15.
- Uses Qiskit 0.46.0. Metrics are pass@1 and pass@5 (n=5), process fidelity |Tr(U_ref†U_gen)/d|², and KL divergence below 0.05 for measurement distributions.
- Best pass@1 is 0.38 (DeepSeek-R1). Best pass@5 is 0.5 (Gemini 2.5 Flash). Average process fidelity ranges from 14% (CodeLlama-7B) to 52% (Claude 3.7 Sonnet).
- No hardware, transpilation, noise or coupling-map evaluation.
- Repo: [github.com/GuoXiaoYu1125/Quanbench](https://github.com/GuoXiaoYu1125/Quanbench).
- Failure modes in frequency order: semantic logic errors (e.g. wrong Grover oracle) > structural errors (e.g. same control and target in `cx`) > gate overuse or misuse > deprecated APIs. Every model except Gemini 2.5, DeepSeek V3 and R1 used the deprecated `cu1`.
- The ORNL audit (2610.28678) reports that all 117 QuanBench-117 test scripts define unittest classes with no top-level call, so the tests never run. Canonical code runs in the candidate namespace, so an empty candidate can pass. 17 tasks fail for every model because of benchmark-owned imports. — [arXiv 2610.28678 HTML](https://arxiv.org/html/2610.28678)
- In the audit, QuanBench-44 best is Claude Fable 5.1 at 60.0% [45.9–73.6], and QuanBench-117 best is about 84–85%. Both are flagged as needing revalidation. — [arXiv 2610.28678](https://arxiv.org/pdf/2610.28678)

**QuanBench+ (arXiv 2604.08570; Slim et al., AUB and KAUST; 2026)** — [arXiv](https://arxiv.org/html/2604.08570)
- 42 tasks taken from QuanBench (31 algorithm, 6 state preparation, 5 decomposition), each implemented in Qiskit 0.46.0, Cirq 1.6.1 and PennyLane 0.43.1. KL < 0.05 acceptance was calibrated from 1,000 canonical runs (99.7th percentile 0.048). Process fidelity was deliberately dropped as a correctness metric.
- 12 models. Best pass@1: Qiskit 59.5% (Gemini-3-Pro), Cirq 54.8% (Gemini-3-Pro), PennyLane 42.9% (GPT-5.1).
- With up to 5 feedback/repair rounds: Qiskit 83.3% (GPT-5.1), Cirq 76.2%, PennyLane 66.7%. Most of the gain comes in the first 2–3 rounds. Wrong tasks fell from 977 to 665.
- First-attempt failures: wrong answer 46.7%, logic error 25.0%, missing methods or gates 11.8%, shape mismatch 8.0%, syntax 4.7%, qubit-specification errors 3.9%.
- No hardware aspects tested. Repo: [github.com/JawadKotaichh/quanbench-plus](https://github.com/JawadKotaichh/quanbench-plus).

**QHackBench (arXiv 2506.20008; v1 2025-06-24, v2 2025-08-29; Basit et al., NYU Abu Dhabi)** — [abs](https://arxiv.org/abs/2506.20008), [PDF v2](https://arxiv.org/pdf/2506.20008v2)
- PennyLane. 49 challenges from QHack 2023 (28) and 2024 (21), plus 8 zero-point tutorials.
- Best non-RAG average accuracy: DeepSeek V3 49.4%, LLaMA 4 44.0%, GPT-4.1 34.5%, Claude 3.7 31.0%, Qwen 3 10.7%.
- RAG often hurt. Claude 3.7 and Qwen 3 scored 0% with RAG, and DeepSeek V3 fell to 18.5%. A multi-agent refinement pipeline with o3-mini "consistently outperforms" both, but no numbers are given.
- The error table has very high "No Output" rates: 95.3% for Claude 3.7 and 94.0% for DeepSeek-V3. This points to harness or format problems.
- No QHackBench repo URL. The authors "commit to publicly releasing" it.

**QCoder Benchmark (arXiv 2510.26101 v1/v2; Mikuriya et al., AIST and others; INLG 2025 per [ACL Anthology](https://aclanthology.org/2025.inlg-main.43))** — [arXiv v2](https://arxiv.org/html/2510.26101v2)
- 58 problems from the QCoder contest platform, with about 30 human Qiskit solutions per problem (1,740 pairs). The model writes the body of `solve() -> QuantumCircuit`.
- The evaluator checks four things in order: runtime errors, unsupported gates after transpilation, circuit depth against a per-problem threshold, and output-state fidelity on a simulator. This is the only mainstream benchmark that enforces gate-set and depth constraints.
- Success rates: o3 65.52%, DeepSeek-R1-Distill-70B 29.31%, GPT-4o-mini 18.97%, GPT-3.5-turbo 10.34%. The average human submission scores 39.98%.
- Inconsistency: the abstract says o3 reaches "up to 78%" and names GPT-4o for the 18.97% result, but the table says GPT-4o-mini.
- o3 errors: 0% runtime, 1.72% depth violation, 18.97% wrong output. GPT-3.5: 36.21% runtime, 12.06% depth violation, 31.03% wrong output.
- Dataset not yet public (academic, non-commercial licence planned). Project page: [qcoder-bench.github.io](https://qcoder-bench.github.io/).
- In the ORNL audit, QCoder (67 tasks, judge-scored) best is Claude Fable 5.1 at 43.0%, then GPT-6 Astra at 32.8%. GPT-5 returned empty output 63.0% of the time. — [arXiv 2610.28678](https://arxiv.org/pdf/2610.28678)

**Qiskit QuantumKatas (arXiv 2605.27210 v1, 2026-05-26; Cruz-Benito, Faro, IBM)** — [arXiv](https://arxiv.org/abs/2605.27210)
- Microsoft's Q# Katas ported to Qiskit: 350 tasks in 26 categories, verified deterministically by classical simulation.
- 16 LLMs × 7 prompting configs = 39,200 runs. Best-config pass rates range from 32.3% to 83.1%. Frontier models lead open models by 26.1 points on average.
- Easiest categories: SimonsAlgorithm 82.1%, BasicGates 81.6%. Hardest: SolveSATWithGrover 34.4%, DistinguishUnitaries 40.0%.
- Few-shot-5 (57.8% mean) beats chain-of-thought (56.3%).
- No hardware constraints mentioned (abstract only).

**QuantumBenchEval (QBE), in the ORNL audit (arXiv 2610.28678)** — [arXiv HTML](https://arxiv.org/html/2610.28678)
- 96 tasks across 6 application topics: T1 weighted MaxCut, T2 constrained job selection, T3 VQE (H2/STO-3G, rubric with LLM judge), T4 TFIM phase transition, T5 Rydberg MIS, T6 NUMA-aware bisection.
- Key finding on evaluator sensitivity: removing checks for quantities the prompts never specified moved GPT-6 Astra on unchanged outputs from 0% to 94.1% on T1 and from 1.2% to 92.9% on T6.
- The visible text does not mention transpilation, native-gate or noise checks. The paper notes one QBE check that misses SWAP inflation under a linear coupling map.
- A "Quantum Arena" leaderboard is mentioned. I found no repo URL.

**StabilizerBench (arXiv 2604.21287 v1, 2026-04-23; Paz et al.)** — [arXiv](https://arxiv.org/abs/2604.21287)
- A SWE-bench-style agent benchmark for QEC circuits: 192 stabilizer codes across 12 families, 4–196 qubits, distances 2–21.
- Three tasks: state-preparation synthesis, constrained optimization, fault-tolerant synthesis. Verification uses Gottesman–Knill.
- Lists "qubit routing" among the competencies tested and uses fault-tolerance metrics.
- Three unnamed frontier agents were evaluated. No numbers on the abstract page.

**Other related 2025–2026 work (not pure codegen benchmarks):**
- "Gatekeepers and Hallucinations" (arXiv 2606.18422, 2026-06-16): a layered framework for LLM-generated VQE circuits (H2/STO-3G/UCCSD) with a 7-criterion gatekeeper rubric, a fidelity check, a "design entropy" metric and 5 failure modes. No numbers on the abstract page. — [arXiv](https://arxiv.org/abs/2606.18422)
- "Automating quantum circuit optimization with AI agents" (Crichigno, Flammia; arXiv 2610.31352, 2026-10-23): agents iterate against a frozen exact verifier on fermion-to-qubit encoding, Hamiltonian layout and unitary synthesis. Reports up to 73% reduction in the cost being optimized. — [arXiv](https://arxiv.org/abs/2610.31352)
- Review: "Generative AI for Quantum Circuits and Quantum Code: A Technical Review and Taxonomy" (Merilehto, arXiv 2603.16216, 2026-03-17). Surveys 13 systems and 5 datasets and finds "none reports end-to-end evaluation on quantum hardware". — [arXiv](https://arxiv.org/abs/2603.16216)
- Also surfaced in search but not read: QAgent, a multi-agent OpenQASM system ([arXiv 2508.20134](https://arxiv.org/pdf/2508.20134)), and Qubrio, multi-agent LLM compilation ([arXiv 2611.02269](https://arxiv.org/pdf/2611.02269)).

### Inferences
- Across benchmarks, execution-feedback or agentic loops add about 20–25 points: QuanBench+ Qiskit 59.5 → 83.3, Qiskit HumanEval about 60–65 → 85 in 2603.22184, and QCoder gains most from iteration 1 to 2. This is the most consistent quantitative pattern in the literature.
- Benchmark reliability is now a first-order issue. The ORNL audit shows harness defects (QuanBench tests that never run, undisclosed checks) can move scores by more than 90 points. "No output" or empty-output rates of 40–95% (GPT-5 in the audit, QHackBench) suggest many low scores measure format compliance rather than quantum skill.

### Gaps
- I did not clone QuanBench, QuanBench+, QHackBench or QCoder (not required, and QCoder and QHackBench data are not public), so their hardware-keyword counts are unverified.
- StabilizerBench headline numbers and named agents, and QBE's full tier table, were not on the pages I read.
- I found no dedicated OpenQASM-only or Cirq-only benchmark beyond QuanBench+'s Cirq track and QCircuitBench's QASM/Cirq versions.

## Q4. Raw-data step: do the benchmarks test hardware-readiness or only logical correctness / API usage?

### Takeaway
In Qiskit HumanEval, about 33 of 151 tasks (22%) by manual classification ask for something hardware-related: transpile to a fake or real backend, a basis gate set, a coupling map or routing, a layout, or backend noise and error properties. Only 12 test functions actually check hardware compliance: basis-gate whitelist, CheckMap, or layout. Most of these tasks test whether the model knows the Qiskit transpiler and Runtime API, not whether it can make a circuit hardware-efficient.

In QCircuitBench, nothing checks hardware: 0/53 descriptions and 0/57 verification scripts mention `coupling_map` or `noise`. Every "backend" mention in the 28-task subset tells the model to use only the provided `aer_sim`.

### Cited Findings (my own counts; commands below)
**Setup.** Repos cloned into fresh directories. Nothing from them was executed; analysis used my own scripts in `/home/claude/research_scripts/` run with `python3 -I`.
```
git clone --depth 1 https://github.com/qiskit-community/qiskit-human-eval.git /home/claude/research_raw/qiskit-human-eval   # HEAD 555f329 (2026-10-08)
git clone --depth 1 https://github.com/EstelYang/QCircuitNet_Dataset.git /home/claude/research_raw/QCircuitNet_Dataset     # HEAD bdeb8c4 (2026-05-06)
python3 -I /home/claude/research_scripts/he_count.py  .../dataset/dataset_qiskit_test_human_eval.json
python3 -I /home/claude/research_scripts/he_count2.py .../dataset_qiskit_test_human_eval.json .../dataset_qiskit_test_human_eval_hard.json
python3 -I /home/claude/research_scripts/he_tests.py  .../dataset_qiskit_test_human_eval.json
```
(`gh search` was unavailable because no GitHub account was linked. Plain `git clone` of public repos worked.)

**Qiskit HumanEval: raw keyword counts over 151 tasks.** The prompt field includes imports and docstring. "Any" means prompt, canonical solution or test. — [GitHub dataset](https://github.com/qiskit-community/qiskit-human-eval/tree/main/dataset)

| keyword | tasks (prompt) | tasks (any field) |
|---|---|---|
| transpile | 30 | 33 |
| backend | 35 | 46 |
| coupling_map | 2 | 10 |
| basis_gates | 0 | 4 |
| noise | 2 | 2 |
| fidelity | 2 | 5 |
| generate_preset_pass_manager | 18 | 19 |
| Fake (fake backends) | 21 | 22 |
| AerSimulator | 17 | 26 |
| Sampler | 21 | 30 |
| QiskitRuntimeService | 5 | 7 |
| optimization_level | 0 | 20 |
| layout | 5 | 8 |

- The naive regex `transpile|backend|coupling_map|basis_gates|noise|fidelity|pass_?manager|optimization_level|layout|Target` matches 52 tasks on the prompt and 64 on any field. It over-counts because "the Aer simulator as backend" matches `backend`.
- Docstring-only regex classes:
  - Hardware target (Fake*/ibm_* backend, least busy, coupling, basis or gateset, layout, routing or SWAP, IBMBackend, transpiler service): 33 tasks. After manual review, 4 of these are false positives: 37 (Aer as backend), 63 (BB84 "basis"), 73 (X-basis measurement), 117 (TwoQubitBasisDecomposer). Task 132 (Runtime Batch) is borderline.
  - Noise, error, readout or fidelity: 8 tasks (98, 115, 123, 124, 126, 129, 135, 143). Of these, 126 and 143 are fidelity maths, not hardware.
  - Union of the two classes: 38 tasks (20 basic, 15 intermediate, 3 difficult).
- Manual classification of genuine hardware-related tasks, 33/151 ≈ 22%:
  - Transpile or run on a specific device: 16, 18, 19, 20, 21, 22, 29, 34, 35, 43, 96, 102, 104, 122, 146 (15 tasks).
  - Basis or gate-set decomposition: 10, 17, 100, 117 (4).
  - Coupling map or routing: 25, 101, 114, 148 (4).
  - Backend properties, noise or error: 97, 98, 103, 115, 123, 124, 129, 131, 134, 135 (10).
- What the tests actually check:
  - Basis-gate or instruction-name whitelist: 6 tests (10, 16, 17, 101, 129, 134).
  - `CheckMap` coupling compliance: 2 (25, 148).
  - `.layout` checks: 4 (18, 19, 20, 146).
  - Depth bound: 1 (task 19, "depth < …" after opt level 3).
  - Together that is about 12 distinct tasks (8%) that verify a hardware property of the output.
  - For comparison, 49 tests (32%) use Operator/Statevector equivalence (logical correctness) and 15 check counts or distributions.
- No task scores transpiled cost against a baseline. Task 104 computes a weighted cost (2-qubit gate = 5, rz = 1, other = 2) across FakeOsaka, Sherbrooke and Brisbane, but checks against a hard-coded value that CI skips as version-sensitive. Task 102 asks which backend gives the fewest instructions.
- `scripts/skip_ci.txt` skips 11 tasks: 8 need IBM Quantum credentials (43, 97, 98, 122, 129, 133, 134, 146), 2 need Graphviz (29, 123), and 1 is version-sensitive (104). So even IBM's own CI cannot run many of the real-hardware-flavored tasks.
- Imports in Standard prompts: 43/151 import `qiskit_ibm_runtime` and 19/151 import `qiskit_aer`. Hardware-adjacent tasks are mostly API recall: which fake backend class, which pass manager, which Sampler options.

**QCircuitBench (QCircuitNet_Dataset).** — [GitHub](https://github.com/EstelYang/QCircuitNet_Dataset)
```
git ls-files '*description*.txt' | grep -v Cirq | xargs grep -l -i -- "$k" | wc -l    # per keyword k
git ls-files '*verification.py'  | grep -v Cirq | xargs grep -l -i -- "$k" | wc -l
```

| keyword | description files (53) | verification.py (57) |
|---|---|---|
| transpile | 15 | 51 |
| backend | 15 | 0 |
| coupling_map | 0 | 0 |
| basis_gates | 0 | 1 |
| noise | 0 | 0 |
| fidelity | 1 | 10 |
| gate_count | 0 | 54 |
| AerSimulator | 32 | 51 |
| native | 0 | 0 |
| depth | 0 | 0 |

- The 15 "backend" mentions in the 28-task subset are instructions not to use a backend: "do NOT use Aer (deprecated) - do NOT create your own backend; only use the provided aer_sim".
- The single `basis_gates` hit (ternary Simon) is the reference code transpiling a helper gate to ['u1','u2','u3','cx'], not a check on the model's output.
- `transpile` in the verifiers is `transpile(circuit, aer_sim)` for simulation.
- `gate_count` is raw `count_ops()` relative to ground truth, so it is a logical resource metric, not a hardware one.
- Conclusion: 0 of 28 benchmark tasks test native gates, connectivity or noise.

**Other benchmarks (from papers, not raw data):**
- QCoder checks unsupported gates after transpilation and a depth limit. — [arXiv 2510.26101v2](https://arxiv.org/html/2510.26101v2)
- QuanBench and QuanBench+ explicitly exclude hardware and noise. — [2510.16779](https://arxiv.org/html/2510.16779v1), [2604.08570](https://arxiv.org/html/2604.08570)
- The Merilehto review: no system reports end-to-end evaluation on quantum hardware. — [2603.16216](https://arxiv.org/abs/2603.16216)

### Inferences
- No public benchmark as of Nov 2026 scores LLM- or agent-generated circuits on hardware-readiness: two-qubit count or depth after transpiling to a real coupling map and native basis versus a Qiskit opt-level-3 baseline, or fidelity under a device noise model. That gap is a defensible contribution for a "usable circuits" project. Example metrics: transpiled 2Q-gate count and depth on FakeBrisbane or Kyiv versus a reference, plus noisy-simulation success probability or fidelity.
- In Qiskit HumanEval, "hardware" tasks reward knowing the transpiler API, e.g. calling `generate_preset_pass_manager(optimization_level=1, backend=FakeCairoV2())`. They do not reward producing a better circuit.

### Gaps
- My keyword classification is regex plus manual review of docstrings. A second reader might classify task 132 (Runtime Batch) or 76 and 86 (custom transpiler passes) differently. With those included the count is about 36 of 151.
- I did not run any canonical solutions, by design.

## Q5. Most common reported failure modes

### Takeaway
Where numbers exist, the largest failure category is wrong logic or wrong answers that run without error, not API errors. QuanBench+ first attempts: 46.7% wrong answer and 25.0% logic error, against 4.7% syntax error. API drift is a real but secondary issue: deprecated `cu1`, OpenQASM-3 constructs Qiskit can't import, and version-sensitive tests. Empty or "no output" responses are a major hidden failure mode in several harnesses.

### Cited Findings
- QuanBench+ first-attempt failures: wrong answer 46.7%, logic 25.0%, missing methods or gates (hallucinated or nonexistent API) 11.8%, shape mismatch 8.0%, syntax 4.7%, qubit-specification 3.9%. After feedback: wrong answer 53.4%, logic 22.0%, missing methods 3.8%. Feedback mostly fixes API and syntax errors, not logic. — [arXiv 2604.08570](https://arxiv.org/html/2604.08570)
- QuanBench, ranked: semantic logic errors (wrong Grover oracle, missing gates) > structural errors (same control and target in `cx`) > gate overuse > deprecated APIs (`cu1` used by every model except Gemini 2.5, DeepSeek V3 and R1). — [arXiv 2510.16779](https://arxiv.org/html/2510.16779v1)
- QCoder: wrong output dominates for strong models (o3: 18.97% wrong output, 1.72% depth violation, 0% runtime). Weak models have many runtime errors (GPT-3.5: 36.21%). — [arXiv 2510.26101v2](https://arxiv.org/html/2510.26101v2)
- QHackBench (PennyLane): "No Output" rates of 55.4–95.3%, runtime errors 3.8–26.4%, syntax errors 0.6–8.0%. Hallucinated APIs are noted only qualitatively. — [arXiv 2506.20008v2](https://arxiv.org/pdf/2506.20008v2)
- QCircuitBench: OpenQASM 3 features or namespaces unsupported by Qiskit's importer; over-applied CX in oracles; correct-looking (high BLEU) but wrong circuits; hardest are QPE, QFT and Grover; possible memorization of tutorial code. — [arXiv 2410.07961v3](https://arxiv.org/html/2410.07961v3)
- ORNL audit: empty outputs (GPT-5 41.9–63.0% across suites); low syntactically valid rates (53% for Gemini 3 Flash on QuanBench-117). Its rule-based labels cover syntax, possible API-version incompatibility, missing imports, signature mismatch, assertion failure and timeout, with no percentages. — [arXiv 2610.28678](https://arxiv.org/pdf/2610.28678)
- Version fragility: QSpark reports the Qiskit HumanEval reference implementation scores lower on the latest Qiskit. — [arXiv 2507.12642v2](https://arxiv.org/html/2507.12642v2). Qiskit HumanEval's own CI skips task 104 as "platform & version sensitive". — [GitHub skip_ci.txt](https://github.com/qiskit-community/qiskit-human-eval)
- Agent failures on QCircuitBench (my parse of the gpt-5.2-codex results): consistent 0 on QFT, W state, swap test, Shor and generalized Simon; partial credit on Grover (0.11) and QPE (≤0.03). — [GitHub results](https://github.com/EstelYang/QCircuitNet_Dataset/tree/main/qcircuitbench_results)

### Inferences
- I found no quantitative study of bit-ordering (Qiskit little-endian) or wrong rotation angles as a separate category. They are probably inside "wrong answer" or "logic error" buckets. The agent's 0% on QFT and QPE in QCircuitBench is consistent with ordering or convention errors, but this is unconfirmed.
- Feedback loops fix API, syntax and hallucination errors well, but leave semantic errors largely in place. So for usable circuits, simulator-based semantic verification (unitary or state equivalence) and hardware-cost checks have to be in the loop. Runtime success alone is not enough.

### Gaps
- No paper I found quantifies bit-ordering errors, angle errors or hallucinated-function rates as separate percentages.
- QHackBench's PennyLane-specific failure details (deprecated APIs, wire errors) are not quantified in the paper.
