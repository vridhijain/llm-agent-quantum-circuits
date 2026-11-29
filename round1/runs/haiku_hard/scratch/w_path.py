import sys, math
sys.path.insert(0, "/home/claude/exp/runs/haiku_hard/scratch")
from util import *
from logic import *
from qiskit import transpile, QuantumCircuit
from qiskit.transpiler import CouplingMap
import itertools
t_ = target()
E = edges_undirected()
adj = {q: set() for q in range(133)}
for a, b in E:
    adj[a].add(b); adj[b].add(a)
# symmetry check
asym = [(a,b) for a,b in E if abs(t_["cz"][(a,b)].error - t_["cz"][(b,a)].error) > 1e-12]
print("asymmetric cz edges:", len(asym), "of", len(E))
ce = {}
for a, b in E:
    e = min(cz_err(a, b), 1.0)
    ce[(a, b)] = -math.log(1 - e) if e < 1 else 99.0
def cc(a, b): return ce[(min(a,b), max(a,b))]
csx = {q: -math.log(1 - sx_err(q)) for q in range(133)}
cro = {q: -math.log(1 - ro_err(q)) for q in range(133)}
paths = []
def dfs(p):
    if len(p) == 8:
        paths.append(tuple(p)); return
    for n in adj[p[-1]]:
        if n not in p:
            p.append(n); dfs(p); p.pop()
for s in range(133):
    dfs([s])
print("paths", len(paths))
def approx(p):
    c = sum(2 * cc(p[i], p[i+1]) for i in range(7))
    c += sum(3 * csx[q] + cro[q] for q in p)
    return c
paths = [p for p in paths if p[0] < p[-1] or True]
paths.sort(key=approx)
psi = w_psi()[:]
def build_for_path(p, seed):
    # logical 8-qubit circuit on a line coupling map, then map to physical
    line = CouplingMap([[i, i+1] for i in range(7)] + [[i+1, i] for i in range(7)])
    tc = transpile(w8(), coupling_map=line, basis_gates=["cz","rz","sx","x","id"],
                   optimization_level=3, initial_layout=list(range(8)), seed_transpiler=seed)
    out = QuantumCircuit(133)
    for inst in tc.data:
        qs = [p[tc.find_bit(q).index] for q in inst.qubits]
        if inst.operation.name == "cz":
            a, b = qs
            # choose orientation with the lower error
            if (a, b) in t_["cz"] and (b, a) in t_["cz"]:
                pass
        out.append(inst.operation, qs)
    return out, list(p)
best = (-1, None)
for p in paths[:int(sys.argv[1])]:
    for seed in range(2):
        qc, outs = build_for_path(p, seed)
        try:
            e = esp(qc, outs)
        except Exception as ex:
            continue
        if e > best[0]:
            f, k = fidelity_check(qc, outs, psi)
            best = (e, p, seed, f, qc.count_ops())
            print("best", round(e, 4), p, seed, round(f, 6), dict(best[4]), flush=True)
