T01: confidence=99% | H + CNOT chain.
T02: confidence=96% | H on q5, grow outward both directions; 6 layers of adjacent CNOTs (risk: grader's depth metric definition).
T03: confidence=97% | Linear W cascade: X(0), then CRY(2*acos(1/sqrt(n-k))) + CX back, exact positive amplitudes.
T04: confidence=96% | Same cascade, all 2q gates (cry, cx) on (k,k+1).
T05: confidence=95% | Textbook QFT (H + cp(pi/2^(j-k))) from top qubit down, then swaps; derived to give +2*pi*i*jk/N little-endian.
T06: confidence=94% | Same QFT core with the swap layer omitted (R*F = C since F = R*C).
T07: confidence=95% | inverse() of the T05-style 4-qubit QFT.
T08: confidence=97% | 3 Grover iterations (mcp oracle on |1011> + mcp diffusion), P(11) ~= 0.961.
T09: confidence=97% | Oracle = CX(0,1) CZ(1,2) CX(0,1) flips {5,6}; one iteration gives P=1 exactly.
T10: confidence=96% | H^4, rzz(0.8) on each edge, rx(1.4) on each qubit.
T11: confidence=78% | Searches FakeTorino calibration for the cheapest 8-node subtree, builds native cz/rz/sx GHZ (7 cz, 15 sx), also tries transpile; self-verifies by statevector and picks best. Untested (one-shot), so API/runtime risk.
T12: confidence=70% | 18-CNOT nearest-neighbour parity network on best 6-qubit line (ring closure via parity walk), plus transpile candidates; self-verifies and picks best score. Untested; API/runtime risk and score may not be optimal.
