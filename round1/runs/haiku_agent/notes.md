T01: confidence=97% | H + 4 CX chain; state fidelity 1.0 checked by statevector.
T02: confidence=88% | Centre Bell pair (5,6) grown outward one qubit per side per layer; all CX adjacent, 2-qubit depth 6 (checked).
T03: confidence=94% | Cascade of CRY + CX on adjacent pairs with amplitudes 1/sqrt(5-i); fidelity 1.0 checked.
T04: confidence=94% | Same cascade as T03 for n=8; adjacent 2-qubit gates only; fidelity 1.0 checked.
T05: confidence=90% | Textbook H + CP network with final swaps; equals F (+ sign, little-endian) up to phase, checked numerically.
T06: confidence=86% | Same network without swaps; checked equal to R·F (apply F then R); no SWAP gates. Residual risk is only the grader's ordering convention for R.
T07: confidence=94% | Inverse of the N=16 QFT built with negated CP angles and reversed order; checked against F^dagger.
T08: confidence=92% | 3 Grover iterations with X-conjugated mcz oracle for 1011; P(11)=0.9613 checked.
T09: confidence=94% | One Grover iteration with phase oracles for 5 and 6; P({5,6})=1.0 checked.
T10: confidence=92% | H layer, RZZ(2*0.4) on each edge, RX(2*0.7) on each qubit; matches the exp-form target checked with dense matrices.
T11: confidence=82% | 8-qubit GHZ as a CX chain on the path 37-33-32-31-18-12-11-10 transpiled to {cz,rz,sx,x}; 7 CZ on couplers; fidelity 1.0 and non-output qubits |0> verified; ESP 0.976 with my own product formula (grader's ESP may differ slightly).
T12: confidence=75% | Ring is not a subgraph of FakeTorino, so SWAP routing is needed: 22 CZ, ISA-legal, fidelity 1.0 and ancillas returned to |0> verified; ESP 0.927 is the best of a limited layout/seed search, not a proven optimum.
