T01: confidence=98% | H + CX chain.
T02: confidence=95% | Centre-out CX expansion on a line, 2q depth 6.
T03: confidence=93% | Cascade of cry + cx with exact angles; amplitudes all +1/sqrt5.
T04: confidence=92% | Same cascade, nearest-neighbour only.
T05: confidence=90% | Standard H/CP cascade plus swaps; relies on Qiskit QFT sign convention being +i.
T06: confidence=86% | Core cascade without swaps, since R*F equals the core; depends on my bit-reversal reasoning.
T07: confidence=90% | Inverse of manually built QFT.
T08: confidence=94% | 3 iterations, p about 0.961.
T09: confidence=93% | 1 iteration; oracle via cx/cz/cx; exact P=1.
T10: confidence=92% | rzz(2g), rx(2b); phase and convention untested.
T11: confidence=80% | Best-fidelity 8-path, transpile with fixed layout; never run, API details (final_index_layout) unverified.
T12: confidence=72% | Transpile with routing, best of 6 seeds by estimated success; unverified, success score probably not optimal.
