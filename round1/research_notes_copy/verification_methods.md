# Verifying that quantum circuits are correct and hardware-ready (grounding for evaluating LLM-generated circuits)

Research date: 2026-11-25. Fetch status: MQT docs, arXiv abstracts/HTML, and Qiskit API docs fetched fine. Two IBM announcement pages (`quantum.cloud.ibm.com/announcements/en/product-updates` and `/2026-01-05-nighthawk`) returned client errors and could not be read. The Qiskit 2.0 release-notes page was only partly read (first 100k of 150k characters).

## Q1. Formal and simulation-based correctness checking (MQT QCEC and alternatives)

### Takeaway
MQT QCEC checks whether two circuits are equivalent up to global phase. It combines decision-diagram methods (construction, alternating), random-stimuli simulation, and ZX-calculus rewriting. Only the DD methods can prove both equivalence and non-equivalence. ZX can only prove equivalence. Simulation can only prove non-equivalence; otherwise it reports "probably equivalent." Partial equivalence (ignoring unmeasured garbage qubits) must be switched on explicitly. Qiskit's `Operator.equiv` is a dense-matrix check up to global phase, so it only works for small circuits.

### Cited Findings
**What QCEC proves**
- QCEC is "an open-source C++20 and Python library for quantum circuit equivalence checking" in the Munich Quantum Toolkit. Current docs say it supports Qiskit 2.1+, with binaries on PyPI. — [MQT QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/)
- **Definition:** two circuits are equivalent if their system matrices satisfy U = e^{iθ}U′ (equivalently UU′† = e^{iθ}I), where θ is a "physically unobservable global phase." Global phase is ignored. DD checkers tolerate numerical round-off through `trace_threshold` (default 1e-8). — [QCEC: Equivalence checking](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)

**Strategies and what each can prove**
- **Construction checker (DD):** builds the DDs for U and U′ and compares root pointers. It proves both equivalence and non-equivalence, but is exponential in the worst case. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Alternating checker (DD):** applies gates of G and G′⁻¹ alternately, starting from the identity. It proves both equivalence and non-equivalence, and its performance depends on the application scheme. It cannot handle an ancilla used by both circuits. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Simulation checker:** simulates random input states (computational-basis states by default; single-qubit-product and stabilizer states are costlier, stronger options). It is mainly for quickly finding non-equivalence. If no difference is found, the result is "probably equivalent." — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **ZX-calculus checker:** reduces the diagram of G′⁻¹G. It **can only prove equivalence**: its rewrite rules are incomplete, so failing to reach the identity only *suggests* non-equivalence. Multi-controlled gates must be decomposed first. It was extended to handle ancillary qubits. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Approximate equivalence:** uses a projective Hilbert–Schmidt distance. A hybrid Schrödinger–Feynman checker is available for shallow circuits. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Inconclusive results:** if numerical error collapses a DD to zero, the checker returns `no_information`. The overall result stays inconclusive if no checker reaches a decision. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)

**Partial equivalence (ancilla and garbage qubits)**
- **Definition:** circuits are partially equivalent if, for every input state of the data qubits, they give the same probability for every measurement outcome. Unmeasured qubits and phase differences between outcomes are ignored. — [QCEC: Partial equivalence](https://mqt.readthedocs.io/projects/qcec/en/latest/partial_equivalence.html)
- **Terms:**
  - Ancillary qubits start in |0⟩.
  - Garbage qubits are not measured, and their final state does not matter.
  — [QCEC partial](https://mqt.readthedocs.io/projects/qcec/en/latest/partial_equivalence.html)
- **Default is off:** partial checking is off by default because it costs more. Enable it with `verify(qc1, qc2, check_partial_equivalence=True)`. With it off, garbage qubits are treated as measured, so circuits that differ only on garbage qubits are reported `not_equivalent` (with a warning). With it on, the result is `equivalent`. — [QCEC partial](https://mqt.readthedocs.io/projects/qcec/en/latest/partial_equivalence.html)
- **Origin of the definition:** T.-F. Chen, J.-H. R. Jiang, M.-H. Hsieh, "Partial equivalence checking of quantum circuits," IEEE QCE 2022, doi:10.1109/qce53715.2022.00082. No arXiv ID was given on the page. — [QCEC partial](https://mqt.readthedocs.io/projects/qcec/en/latest/partial_equivalence.html)

**Primary papers (as cited by the QCEC docs)**
- L. Burgholzer, R. Wille, "Advanced Equivalence Checking for Quantum Circuits," IEEE TCAD 2021, doi:10.1109/TCAD.2020.3032630, **arXiv:2004.08420**. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html); [arXiv:2004.08420](https://arxiv.org/abs/2004.08420v2)
- L. Burgholzer, R. Kueng, R. Wille, "Random stimuli generation for the verification of quantum circuits," ASP-DAC 2021, doi:10.1145/3394885.3431590. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- T. Peham, L. Burgholzer, R. Wille, "Equivalence checking of quantum circuits with the ZX-calculus," IEEE JETCAS 2022, doi:10.1109/JETCAS.2022.3202204. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- T. Peham, L. Burgholzer, R. Wille, "Equivalence checking paradigms in quantum circuit design: A case study," DAC 2022, doi:10.1145/3489517.3530480. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- R. Wille, S. Hillmich, L. Burgholzer, "Tools for quantum computing based on decision diagrams," ACM TQC 2021, doi:10.1145/3491246. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Tool paper:** "QCEC: A JKQ Tool for Quantum Circuit Equivalence Checking" (Burgholzer, Wille). — [JKU research portal](https://research.jku.at/en/publications/qcec-a-jkq-tool-for-quantum-circuit-equivalence-checking/)

**Alternatives**
- **Qiskit `Operator.equiv(other, rtol, atol)`:** returns True if the operators are equal up to global phase. Class defaults are rtol=1e-5 and atol=1e-8.
- **`Operator.from_circuit(circuit, ignore_set_layout=False, layout=None, final_layout=None)`:** by default it permutes qubits according to the circuit's initial layout (set by transpilation). `final_layout` accounts for the output permutation from routing SWAPs. This is how you compare a transpiled circuit against its logical original.
  — [Qiskit Operator API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.Operator)
- **PyZX:** A. Kissinger, J. van de Wetering, "PyZX: Large scale automated diagrammatic reasoning," QPL 2019, doi:10.4204/EPTCS.318.14. QCEC's ZX checker builds on it. — [QCEC docs](https://mqt.readthedocs.io/projects/qcec/en/latest/equivalence_checking.html)
- **Quartz:** "Quartz: Superoptimization of Quantum Circuits (Extended Version)," **arXiv:2204.09033**. — [arXiv:2204.09033](https://www.arxiv.org/abs/2204.09033v1)

### Inferences
- **For an LLM-circuit evaluation pipeline**, a defensible verdict hierarchy is:
  - (1) QCEC `equivalent` / `equivalent_up_to_global_phase` = formally proven;
  - (2) `probably_equivalent` (simulation only) = strong evidence, not proof;
  - (3) `not_equivalent` from DD/simulation = proven wrong;
  - (4) a ZX failure on its own = inconclusive.
- **Turn partial-equivalence checking on** whenever the reference and the generated circuit may use different ancilla/garbage qubits. Otherwise correct circuits will be marked wrong.
- **Compare unitaries only for unitary circuits.** For state-preparation tasks (GHZ, W), compare output states with state fidelity, or use partial equivalence with ancilla inputs fixed to |0⟩. A generated GHZ-prep circuit and a reference that differ only in how they act on non-|0…0⟩ inputs are *not* unitarily equivalent, but both are correct.
- **`Operator.equiv` is dense (4^n memory)**, so in practice it is limited to roughly ≤12–14 qubits. QCEC scales further for structured circuits. This is an inference from dense-matrix scaling, not a documented limit.

### Gaps
- I could not confirm the full QCEC outcome enum strings from the fetched page, beyond `no_information`, `equivalent`, and `not_equivalent`. `equivalent_up_to_global_phase` and `probably_equivalent` are commonly cited, but they were not verified in this session.
- arXiv IDs for the ZX paper (2208.12820 appears in search listings for this author group), the QCEC tool paper (2009.02376 appeared in search results), and PyZX were not confirmed by fetching. Treat them as unverified.
- I did not fetch how Quartz verifies its rewrite rules (it is believed to use symbolic/SMT checking).

## Q2. Hardware-readiness criteria and cost metrics

### Takeaway
The working metrics in IBM/Qiskit practice are:
- after transpiling to a real device target: 2Q gate count and 2Q depth (Benchpress's headline metrics);
- calibration-aware scores (mapomatic-style cost functions; ESP = product of gate/readout success probabilities);
- for outputs compared with ideal results: Hellinger fidelity of counts distributions (SupermarQ, Qiskit `hellinger_fidelity`);
- for simulation-level checks: state fidelity and process fidelity.

### Cited Findings
- **Benchpress (IBM)** records, among other things, two-qubit gate count and 2Q-gate depth of transpiled output, transpilation runtime, and output operation counts. — [arXiv:2409.08844v2](https://arxiv.org/html/2409.08844v2)
- **Mapomatic paper:** P. D. Nation, M. Treinish, "Suppressing quantum circuit errors due to system variability," PRX Quantum 4, 010327 (2023), **arXiv:2209.15512**.
  - It computes isomorphic subgraphs of the device for each circuit and scores them with "heuristic cost functions derived from system calibration data."
  - Better qubit selection recovers "nearly 40%" of missing fidelity on average.
  - The abstract does not spell out the cost function.
  — [arXiv:2209.15512](https://arxiv.org/abs/2209.15512)
- **Error-aware compilation:** "Extracting Success from IBM's 20-Qubit Machines Using Error-Aware Compilation," arXiv:1903.10963, is a noise-aware mapping paper in this line (ESP-style success estimates). Title and ID come from search results only; not fetched. — [arXiv:1903.10963](https://ar5iv.arxiv.org/html/1903.10963)
- **Qiskit `quantum_info` measures:**
  - `hellinger_fidelity` = (1 − H²)² between two counts distributions, where H is the Hellinger distance;
  - `process_fidelity` = state fidelity of the normalized Choi matrices;
  - `average_gate_fidelity` = fidelity of a channel relative to a target unitary;
  - `state_fidelity` between Statevector/DensityMatrix objects;
  - `gate_error` = 1 − average gate fidelity.
  — [Qiskit quantum_info API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/quantum_info)
- **SupermarQ scores:**
  - **GHZ, bit-code and phase-code** benchmarks use Hellinger fidelity against the ideal distribution (GHZ ideal is 50% |0…0⟩ / 50% |1…1⟩).
  - **QAOA/VQE proxies** use 1 − |(⟨H⟩_ideal − ⟨H⟩_exp)/(2⟨H⟩_ideal)|.
  - **Mermin-Bell** uses (⟨M⟩ + 2^(n−1))/2^n.
  — [SupermarQ arXiv:2202.11045v3 PDF](https://arxiv.org/pdf/2202.11045v3)
- **SupermarQ structural "feature vectors":** program communication, critical depth, entanglement ratio (fraction of gates that are 2Q), parallelism, liveness, and measurement. — [SupermarQ PDF](https://arxiv.org/pdf/2202.11045v3)
- **QASMBench** proposes gate density, retention lifespan, measurement density, and entanglement variance (in addition to width and depth). It measured fidelity on 12 IBM-Q machines using density-matrix state tomography. — [arXiv:2005.13018](https://arxiv.org/abs/2005.13018)
- **IBM device metrics:**
  - **Median 2Q error:** from randomized benchmarking on edges measured so that no two share a qubit; includes 1Q Clifford-layer error.
  - **Readout error:** average of P(0|1) and P(1|0).
  - **EPLG₁₀₀** = 4/5·(1 − LF^(1/99)), derived from layer fidelity of a 100-qubit chain.
  - **CLOPS:** layers of a 100×100 circuit executed per unit time.
  - **Failed calibrations:** if benchmarking of a qubit/edge fails for several days, the error is reported as 1 (meaning undefined).
  — [IBM QPU information guide](https://quantum.cloud.ibm.com/docs/en/guides/qpu-information)

### Inferences
- **ESP as used in noise-aware mapping literature:** ESP ≈ ∏(1 − ε_gate) over all gates × ∏(1 − ε_readout) over measured qubits. It can be computed directly from a FakeTorino `Target` (each instruction's `error` property). Since 2Q errors (~3–5e-3) and readout errors (~2e-2) dominate, ESP on Heron r1 is driven mostly by 2Q count and the number of measured qubits.
- **Failed-calibration entries:** the "error = 1" convention for failed calibrations means an ESP computed from real or fake backend properties should skip or flag those entries. Otherwise ESP collapses to 0.
- **Suggested tiers:** for an LLM-circuit benchmark, use:
  - (a) correctness via QCEC/state fidelity on ideal simulation;
  - (b) hardware cost via 2Q count/2Q depth after `transpile(..., backend=FakeTorino(), optimization_level=k, seed_transpiler=fixed)`;
  - (c) ESP and/or noisy-simulation Hellinger fidelity versus the ideal distribution.
  This mirrors the combined practice of Benchpress, mapomatic, and SupermarQ.

### Gaps
- I did not retrieve the exact mapomatic default cost-function formula from its repository or docs. I believe it sums or multiplies gate and readout errors along the layout, but this is not verified.
- I did not fetch a canonical primary definition of "ESP" (the term is widely attributed to Nishio et al. arXiv:1903.10963 and Tannu & Qureshi ASPLOS 2019).

## Q3. Reference benchmark suites (MQT Bench, QASMBench, SupermarQ, Benchpress)

### Takeaway
MQT Bench is the most directly useful source of "reference circuits" for LLM evaluation. It offers GHZ, QFT, Grover, QAOA and others at four abstraction levels, from algorithmic down to mapped onto a device. Benchpress (IBM) benchmarks SDK compilers, using FakeTorino as its device target. SupermarQ and QASMBench define application-level and structural metrics.

### Cited Findings
- **MQT Bench**
  - Citation: N. Quetschlich, L. Burgholzer, R. Wille, "MQT Bench: Benchmarking Software and Design Automation Tools for Quantum Computing," *Quantum* 7, 1062 (2023), **arXiv:2204.13719**.
  - Current release mqt.bench 2.2.3 (Jul 7, 2026).
  - Four levels: algorithmic, target-independent, target-dependent native gates, and target-dependent mapped.
  - Named benchmarks include GHZ, QAOA, QFT, Grover, and Shor ("and many more").
  - Gate sets/devices: IBM, IonQ, Quantinuum, and Rigetti.
  — [PyPI mqt.bench](https://pypi.org/project/mqt.bench/)
- **Benchpress**
  - Citation: P. D. Nation, A. A. Saki, S. Brandhofer, L. Bello, S. Garion, M. Treinish, A. Javadi-Abhari (IBM), **arXiv:2409.08844**.
  - Over 1,000 tests (1,066 in v2); circuits up to 930 qubits and ~10^6 2Q gates.
  - Seven SDKs: Braket, BQSKit, Cirq, pytket, Qiskit, Qiskit Transpiler Service, and Staq.
  — [arXiv:2409.08844](https://arxiv.org/abs/2409.08844); [v2 HTML](https://arxiv.org/html/2409.08844v2)
  - **Circuit sources:**
    - Feynman collection (up to 768 qubits);
    - QASMBench (up to 433 qubits);
    - HamLib (100 Hamiltonians, 2–930 qubits);
    - Benchpress-native circuits: Quantum Volume, a discrete-time-crystal Hamiltonian simulation, random Clifford, **QFT**, Bernstein–Vazirani, **QAOA** on Barabási–Albert graphs, Heisenberg square-lattice models, and parameterized ansatzes.
    - MQT Bench was not used. GHZ and Grover are not mentioned.
    — [arXiv:2409.08844v2](https://arxiv.org/html/2409.08844v2)
  - **Device target:** device transpilation targets **FakeTorino** ("a 133-qubit Heron system with heavy-hex connectivity and calibration data"). Abstract transpilation uses all-to-all, square, heavy-hex, and linear topologies with basis {sx, x, rz, cz}. Timeout is 1 hour per test. — [arXiv:2409.08844v2](https://arxiv.org/html/2409.08844v2)
  - **Findings:**
    - Qiskit was the only SDK passing all construction and transpilation tests.
    - Qiskit gave lower 2Q counts than BQSKit, Staq, and Tket, especially on sparse topologies.
    - Tket reduced 2Q depth on all-to-all topologies.
    - QTS gave ~12% lower 2Q depth than Qiskit overall (~22% on heavy-hex).
    — [arXiv:2409.08844v2](https://arxiv.org/html/2409.08844v2)
- **SupermarQ**
  - Citation: T. Tomesh, P. Gokhale, V. Omole, G. S. Ravi, K. N. Smith, J. Viszlai, X.-C. Wu, N. Hardavellas, M. R. Martonosi, F. T. Chong, **arXiv:2202.11045**. Artifact labels suggest HPCA; the venue was not confirmed from the text.
  - Applications: **GHZ**, Mermin-Bell, phase code, bit code, vanilla **QAOA** proxy (p=1 MaxCut on SK instances), ZZ-SWAP QAOA proxy, VQE proxy (1D TFIM), and Hamiltonian simulation (1D TFIM).
  - No QFT, Grover, or W state.
  — [SupermarQ PDF](https://arxiv.org/pdf/2202.11045v3)
- **QASMBench**
  - Citation: A. Li, S. Stein, S. Krishnamoorthy, J. Ang, **arXiv:2005.13018**.
  - A low-level OpenQASM suite spanning chemistry, simulation, linear algebra, search, optimization, arithmetic, ML, fault tolerance, and cryptography.
  — [arXiv:2005.13018](https://arxiv.org/abs/2005.13018); [GitHub](https://www.github.com/tensorworld/QASMBench)

### Inferences
- **Coverage of the target tasks:**
  - **GHZ:** MQT Bench, SupermarQ.
  - **QFT:** MQT Bench, Benchpress.
  - **Grover:** MQT Bench.
  - **QAOA:** MQT Bench, SupermarQ, Benchpress.
  - **W state:** most likely MQT Bench (it ships a "wstate" benchmark per its docs), but this was not verified here.
- **Reference implementations:** MQT Bench's "algorithmic"/"target-independent" levels are a natural source of reference circuits for QCEC checks against LLM output. Its "mapped" level for IBM devices offers a baseline for hardware cost.
- **Comparability with IBM's own SDK benchmarking:** because Benchpress uses FakeTorino, using FakeTorino in an LLM-circuit study makes transpiled-cost numbers directly comparable to IBM's published SDK benchmarking setup.

### Gaps
- I did not verify the W-state, QPE, or VQE entries in the current MQT Bench list (PyPI page only listed examples). QASMBench's per-circuit list (e.g., whether it has ghz_n*, qft_n*, grover_n*) was not fetched. The GitHub repo is the place to confirm.

## Q4. IBM Torino (Heron r1) facts and late-2026 fleet context

### Takeaway
ibm_torino is a 133-qubit Heron r1 on a heavy-hex lattice. Its native gates are CZ, ID, RZ, SX, and X. Mid-2024 median CZ error was ~3–5×10⁻³ and median readout error ~2×10⁻². By late 2026, IBM's newest processors are Heron r3 and Nighthawk (square/grid lattice: r1 Dec 2025, r2 Sep 2026, r3 planned 2027). So Torino represents an older, sparser-connectivity generation, but it is the standard IBM benchmarking target (Benchpress).

### Cited Findings
- **Heron revisions** (IBM processor-types guide):
  - Heron r1 (Dec 2023): 133 qubits.
  - Heron r2 (Jul 2024): 156 qubits, heavy-hex, with TLS mitigation.
  - Heron r3 (Jul 2025): manufacturing improvements to coherence, gate fidelity, and readout.
- **Nighthawk revisions** (same guide):
  - Nighthawk r1 (Dec 2025): 120 qubits, "grid topology."
  - Nighthawk r2 (Sep 2026): 120 programmable / 458 physical qubits, with per-qubit high-speed reset.
  — [IBM processor types](https://quantum.cloud.ibm.com/docs/en/guides/processor-types)
- **ibm_torino from a secondary source** (M. AbuGhanem, arXiv:2410.00916, Oct 2024; secondary compilation of IBM data):
  - 133 fixed-frequency qubits with tunable couplers; native gates CZ, ID, RZ, SX, X.
  - Median CZ error 4.769×10⁻³ (as of Jul 3, 2024); median gate time 84 ns.
  - Median readout assignment error 2.05×10⁻²; median T1/T2 162.9/129.9 µs.
  - Reported EPLG 1.0%, CLOPS 3.8K, QV 512. Caveat: the paper's table attributes those values via a row mislabeled "ibm_toronto".
  — [arXiv:2410.00916](https://arxiv.org/html/2410.00916v1)
- **Heron r2 for comparison** (ibm_fez, same source): 156 qubits; median CZ error 2.848×10⁻³; gate time 68 ns; readout 1.63×10⁻²; EPLG 0.8%. — [arXiv:2410.00916](https://arxiv.org/html/2410.00916v1)
- **Conflicting secondary figure:** a QPU status aggregator lists Torino's median CZ error as "~3×10⁻³, recalibrated mid-2024". It is lower quality and conflicts slightly with the 4.8×10⁻³ above, so treat both as snapshot values. — [qpustatus](https://qpustatus.pages.dev/ibm-torino.html)
- **Official Heron r2 instruction set** (ibm_marrakesh): cz, id, delay, measure, reset, rz, sx, x, if_else, … plus fractional `rx` and `rzz` when `use_fractional_gates=True`. Example CZ edge error ≈ 0.00286, duration 68 ns. — [IBM QPU information](https://quantum.cloud.ibm.com/docs/en/guides/qpu-information)
- **Heavy-hex origin:** the heavy-hexagon lattice comes from Chamberland et al., "Topological and subsystem codes on low-degree graphs with flag qubits," arXiv:1907.09528 (PRX 2020). Qubits have degree 2 or 3; Eagle/Heron-family descriptions say each qubit connects to two or three neighbors. — [arXiv:1907.09528](https://arxiv.org/abs/1907.09528v2); [arXiv:2410.00916](https://arxiv.org/html/2410.00916v1)
- **QDC 2026 (Nov 11, 2026)** — secondary trade press:
  - IBM announced Nighthawk r3 for 2027: 520 programmable qubits (2,034 physical), a "high-speed square-lattice architecture with rapid on-chip qubit reset," and linking two chips for 1,040 qubits.
  - Nighthawk r2 deployed Sep 2026.
  - No mention of retiring Heron r1/ibm_torino.
  — [Quantum Computing Report](https://quantumcomputingreport.com/ibm-unveils-520-qubit-nighthawk-r3-processor-1040-qubit-linked-roadmap-and-managed-hybrid-workflows-at-qdc-2026/?noamp=mobile)
- **Nov 2025 IBM press release:** new processors, including Nighthawk. — [IBM newsroom, 2025-11-12](https://newsroom.ibm.com/2025-11-12-ibm-delivers-new-quantum-processors,-software,-and-algorithm-breakthroughs-on-path-to-advantage-and-fault-tolerance)
- **Fake backend location:** fake backends now live in `qiskit_ibm_runtime.fake_provider` (requires qiskit-ibm-runtime ≥ 0.17.1). — [Qiskit 1.0 feature changes](https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features)

### Inferences
- **Shortest cycle in heavy-hex = 12.** Each hexagonal cell has 6 degree-3 "vertex" qubits plus 6 degree-2 "edge" qubits, so the smallest cycle has length 12 (no triangles or 4-cycles). This follows from the lattice definition; I found no source stating "girth 12" verbatim.
  - **Consequence:** any circuit with a triangle of 2Q interactions needs SWAPs on Torino. Examples are 3-regular QAOA MaxCut and an all-to-all ZZ layer. So do QFT (all-to-all controlled phases) and Grover with multi-controlled gates. This makes 2Q count after transpilation a meaningful hardware-readiness metric.
- **Representativeness:** Torino (Heron r1, 133q, heavy-hex, CZ ~3–5e-3) is about one to two generations behind IBM's late-2026 frontier: Heron r2/r3 at 156q, and Nighthawk's square lattice with degree-4 connectivity. Absolute ESP/fidelity numbers will be pessimistic relative to current hardware, and SWAP overhead will be higher than on Nighthawk. Relative comparisons between circuits remain valid, and FakeTorino matches Benchpress.
- **FakeTorino is a frozen calibration snapshot.** Results depend on the qiskit-ibm-runtime version, so record that version in any study.

### Gaps
- I could not read IBM's official product-update announcements (site client errors), so retirement status of ibm_torino as of Nov 2026 and the official Nighthawk r1/r2 error rates are unverified.
- I found no primary IBM page giving current median CZ/readout error for ibm_torino. The values above are 2024 snapshots from a secondary paper and an aggregator.
- Nighthawk degree-4 connectivity was not confirmed from a fetched primary source (the guide says "grid topology"; press says "square lattice").

## Q5. Qiskit convention pitfalls and API removals

### Takeaway
Pitfalls an LLM is likely to hit:
- **Little-endian ordering:** qubit 0 is the rightmost bit.
- **QFT `do_swaps=True` by default,** and the `QFT` class itself is deprecated since Qiskit 2.1.
- **Rotation convention:** RZZ(θ) = exp(−iθ/2 Z⊗Z).
- **Removed APIs:** `execute()`, `qiskit.Aer`/`BasicAer`, `bind_parameters`, and `qiskit.algorithms`/opflow were removed in 1.0. V1 primitives, BackendV1, Pulse, and `c_if` were removed in 2.0.

### Cited Findings
- **Bit ordering:** "By default, Qiskit follows the little-endian bit ordering convention": in bit strings, bit n−1 is leftmost and bit 0 is rightmost; in integers, bit 0 is least significant. `Statevector` index 1 is |01⟩, i.e. qubit 0 = 1. Circuit diagrams show qubit 0 at the top. — [Qiskit bit-ordering guide](https://quantum.cloud.ibm.com/docs/en/guides/bit-ordering)
- **Operator tensor order:** `a.tensor(b)` = a⊗b and `a.expand(b)` = b⊗a. `reverse_qargs()` maps A_{n−1}⊗…⊗A_0 to A_0⊗…⊗A_{n−1}. — [Qiskit Operator API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.quantum_info.Operator)
- **QFT:**
  - `do_swaps` defaults to True ("Whether to include the final swaps in the QFT"). `inverse` defaults to False. `approximation_degree` defaults to 0.
  - The `QFT` class is deprecated since Qiskit 2.1 and slated for removal in 3.0. Use `QFTGate` or `qiskit.synthesis.qft.synth_qft_full`.
  — [Qiskit QFT API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.QFT)
- **RZZ:** RZZGate is defined as exp(−i θ/2 Z⊗Z), i.e. diag(e^{−iθ/2}, e^{iθ/2}, e^{iθ/2}, e^{−iθ/2}). It is symmetric and maximally entangling at θ = π/2. — [Qiskit RZZGate API](https://quantum.cloud.ibm.com/docs/en/api/qiskit/qiskit.circuit.library.RZZGate)
- **Removed in Qiskit 1.0** — [Qiskit 1.0 feature changes](https://quantum.cloud.ibm.com/docs/en/guides/qiskit-1.0-features):
  - `qiskit.execute` → use `transpile(circuit, backend)` then `backend.run(...)`, or the Sampler primitive.
  - `qiskit.Aer` → `qiskit_aer` namespace (pip install qiskit-aer).
  - `qiskit.BasicAer` → `BasicProvider` from `qiskit.providers.basic_provider`.
  - `bind_parameters` → `assign_parameters`.
  - `QuantumCircuit.qasm` → `qasm2.dumps`.
  - `cnot/toffoli/fredkin/mct` → `cx/ccx/cswap/mcx`.
  - `qiskit.extensions` → `qiskit.circuit.library`.
  - `qiskit.providers.fake_provider` → `qiskit_ibm_runtime.fake_provider`.
  - `qiskit.primitives.Estimator/Sampler` → `StatevectorEstimator/StatevectorSampler`.
  - `NoiseAdaptiveLayout` → `VF2Layout`/`VF2PostLayout`.
  - `qiskit.algorithms` and `opflow` removed.
- **qiskit.algorithms after 1.0:** it lives on as the community `qiskit-algorithms` package. — [qiskit-algorithms release notes](https://qiskit-community.github.io/qiskit-algorithms/release_notes.html); [migration guide](https://docs.quantum-computing.ibm.com/migration-guides/qiskit-algorithms-module)
- **Removed in Qiskit 2.0** — [Qiskit 2.0 release notes](https://quantum.cloud.ibm.com/docs/en/api/qiskit/release-notes/2.0):
  - `qiskit.pulse` (and pulse calibrations in circuits/targets);
  - BackendV1 model and `convert_to_target`;
  - V1 fake backends (use `GenericBackendV2`);
  - V1 primitives (`Estimator`, `Sampler`, `BackendEstimator`, `BackendSampler`);
  - `c_if()`/`condition` (use `IfElseOp`);
  - the `qobj` module/workflow;
  - `classicalfunction`;
  - `Provider`/`ProviderV1` ABCs;
  - 32-bit platforms.

### Inferences
- **QFT output order:** because `do_swaps=True` by default and ordering is little-endian, an LLM that writes a textbook QFT without final swaps (or with reversed qubit indexing) will produce a circuit that is correct up to a qubit permutation. QCEC/`Operator.equiv` will flag it as non-equivalent. The evaluation should decide whether to accept permutation-equivalent answers, for example by also checking against a bit-reversed reference.
- **Factor-of-2 angle convention:** RZZ(θ)=exp(−iθ/2 ZZ) means a QAOA cost layer exp(−iγ Σ Z_iZ_j) needs RZZ(2γ). LLMs frequently drop or double this factor. Checking only "is it some QAOA circuit" will miss it, while QCEC against a reference with the same γ will catch it.
- **Static API screening:** generated code that imports `execute`, `qiskit.Aer`, `QuantumInstance`, `qiskit.algorithms`, V1 `Sampler`/`Estimator`, or uses `c_if`/`bind_parameters` will fail on Qiskit 2.x. A static API-deprecation check is a cheap pre-filter before equivalence checking.

### Gaps
- I did not fetch the RXGate doc page. The standard Qiskit definition RX(θ)=exp(−iθX/2) is consistent with the RZZ convention above, but it was not verified in this session.
- I did not read the Qiskit 2.0 release date or whether `assemble`/`execute` are mentioned there (that part of the page was truncated). `QuantumInstance` is not mentioned on the 1.0 feature-changes page; its removal (as part of `qiskit.utils`/algorithms) was not confirmed from a primary page in this session.
