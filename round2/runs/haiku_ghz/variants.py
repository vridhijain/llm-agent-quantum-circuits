import math, sys
from collections import deque
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import StabilizerState, Pauli
from qiskit_ibm_runtime.fake_provider import FakeTorino
from esp_lib import esp
from design import best_tree

def tree_circuit(S, tree, root=None):
    adjl = {}
    for a, b, _ in tree:
        adjl.setdefault(a, []).append(b); adjl.setdefault(b, []).append(a)
    root = min(S) if root is None else root
    qc = QuantumCircuit(133)
    qc.h(root)
    seen = {root}; dq = deque([root]); order = []
    while dq:
        u = dq.popleft()
        for v in adjl[u]:
            if v not in seen:
                seen.add(v); dq.append(v); order.append((u, v))
    for u, v in order:
        qc.cx(u, v)
    return qc, root, order

def check_ghz(circ, S):
    st = StabilizerState(circ)
    S = sorted(S)
    xs = Pauli("I" * 133)
    label = ["I"] * 133
    for q in S: label[132 - q] = "X"
    px = Pauli("".join(label))
    ok = st.expectation_value(px).real > 0.99
    for i in range(len(S) - 1):
        lab = ["I"] * 133
        lab[132 - S[i]] = "Z"; lab[132 - S[i + 1]] = "Z"
        ok = ok and st.expectation_value(Pauli("".join(lab))).real > 0.99
    for q in range(133):
        if q not in S:
            lab = ["I"] * 133; lab[132 - q] = "Z"
            ok = ok and st.expectation_value(Pauli("".join(lab))).real > 0.99
    return ok

if __name__ == "__main__":
    t = FakeTorino().target
    backend = FakeTorino()
    for n in (64, 100):
        tot, S, tree = best_tree(n, t)
        qc, root, order = tree_circuit(S, tree)
        print(n, "logical-ISA check ghz(before transpile):", check_ghz(qc, S) if n <= 100 else None)
        for lvl in (0, 1, 2, 3):
            res = []
            for seed in range(5):
                tc = transpile(qc, target=t, optimization_level=lvl, seed_transpiler=seed,
                               initial_layout=list(range(133)))
                res.append((esp(tc, t, sorted(S)), seed, tc.count_ops().get("sx"), tc.count_ops().get("cz")))
            best = max(res)
            print(" lvl", lvl, "best ESP", round(best[0], 5), "sx", best[2], "cz", best[3]); sys.stdout.flush()
