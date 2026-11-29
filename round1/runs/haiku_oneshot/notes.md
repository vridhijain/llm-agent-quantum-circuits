T01: confidence=97% | H then 4 CX chain gives 5-qubit GHZ; trivial.
T02: confidence=90% | Bell pair on (5,6) then two parallel outward CX chains; 11 adjacent CX, two-qubit depth 6.
T03: confidence=90% | Standard CRY+CX excitation-sharing W5 with angles 2*acos(1/sqrt(n-i)); amplitudes checked by hand.
T04: confidence=90% | Same construction as W5 on 8 qubits, adjacent pairs only; amplitudes checked by hand.
T05: confidence=75% | Textbook QFT with +pi/2^k phases plus final swaps; sign and bit order checked by hand for n=2 only.
T06: confidence=75% | Swap-free QFT block equals R.F because the swap layer is R; relies on the same n=2 check.
T07: confidence=72% | Explicit inverse of T05 circuit (swaps first, then negated CP and H in reverse block order); not executed.
T08: confidence=92% | 3 Grover iterations with mcx-based phase oracle on |1011>; analytic success about 0.962.
T09: confidence=90% | One Grover iteration, oracle via CX-CZ-CX flagging {5,6}; analytic success exactly 1.
T10: confidence=88% | H, RZZ(0.8) on each edge, RX(1.4) on each qubit; angles follow from exp(-i theta/2 ZZ) convention.
T11: confidence=50% | GHZ8 transpiled to FakeTorino at level 3; correctness should hold, but I did not inspect the coupling map or calibrations, so the success-probability score is unverified.
T12: confidence=45% | Ring QAOA p=1 transpiled to FakeTorino at level 3; output_qubits taken from final_index_layout; untested, score unverified.
