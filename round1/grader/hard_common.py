import math, numpy as np
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino
CUBE = [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
def logical(task):
    if task == "H1":
        qc = QuantumCircuit(16); qc.h(0); [qc.cx(i, i+1) for i in range(15)]
    elif task == "H2":
        qc = QuantumCircuit(8); qc.h(range(8)); [qc.rzz(1.0, i, j) for i, j in CUBE]; qc.rx(0.5, range(8))
    else:
        qc = QuantumCircuit(8); qc.x(0)
        for k in range(7): qc.cry(2*np.arccos(np.sqrt(1/(8-k))), k, k+1); qc.cx(k+1, k)
    return qc
def esp(t, be, oq):
    T = be.target; e = 1.0
    for i in t.data:
        nm = i.operation.name; qs = tuple(t.find_bit(q).index for q in i.qubits)
        if nm in T.operation_names and qs in T[nm] and T[nm][qs] is not None and T[nm][qs].error is not None: e *= 1 - T[nm][qs].error
    for p in oq: e *= 1 - T["measure"][(p,)].error
    return e
def pack(t): return {"circuit": t, "output_qubits": [int(x) for x in t.layout.final_index_layout()]}
def o3_best(task, seeds=20):
    be = FakeTorino(); L = logical(task); best = None
    for s in range(seeds):
        t = transpile(L, be, optimization_level=3, seed_transpiler=s); r = pack(t); e = esp(t, be, r["output_qubits"])
        if best is None or e > best[0]: best = (e, r)
    return best[1]
def _graph(be):
    T = be.target; w = {}; adj = {}
    for (a, b), p in T["cz"].items():
        e = p.error if p and p.error is not None else 1.0
        k = (min(a,b), max(a,b)); w[k] = min(w.get(k, 9), -math.log(max(1e-9, 1-e)))
        adj.setdefault(a, set()).add(b); adj.setdefault(b, set()).add(a)
    node = {q: -math.log(max(1e-9, 1 - T["measure"][(q,)].error)) - 2*math.log(max(1e-9, 1-(T["sx"][(q,)].error or 0))) for q in adj}
    return w, adj, node
def greedy_regions(be, n, top=12):
    """Prim-style growth from every start qubit; cost = edge -log fidelity + node readout/sx cost. Returns trees."""
    w, adj, node = _graph(be); out = []
    for s in adj:
        inn = [s]; edges = []; cost = node[s]
        while len(inn) < n:
            cand = [(w[(min(a,b),max(a,b))] + node[b], a, b) for a in inn for b in adj[a] if b not in inn]
            if not cand: break
            c, a, b = min(cand); inn.append(b); edges.append((a, b)); cost += c
        if len(inn) == n: out.append((cost, inn, edges))
    out.sort(key=lambda x: x[0]); return out[:top]
def expert(task, seeds=8):
    be = FakeTorino(); best = None
    regions = greedy_regions(be, 16 if task == "H1" else 8, top=15)
    for cost, nodes, edges in regions:
        if task == "H1":       # GHZ fanned out along the low-error spanning tree (no routing needed)
            idx = {p: i for i, p in enumerate(nodes)}; L = QuantumCircuit(16); L.h(0)
            for a, b in edges: L.cx(idx[a], idx[b])
            layouts = [nodes]
        elif task == "H3":     # W cascade needs a path; use region only if its tree contains a long path -> fall back to layout hint
            L = logical("H3"); layouts = [nodes]
        else:
            L = logical("H2"); layouts = [nodes]
        for lay in layouts:
            for s in range(seeds):
                try: t = transpile(L, be, optimization_level=3, initial_layout=lay, seed_transpiler=s)
                except Exception: continue
                r = pack(t); e = esp(t, be, r["output_qubits"])
                if best is None or e > best[0]: best = (e, r)
    if task == "H3":  # also try best low-error simple paths (cascade is nearest-neighbour)
        w, adj, node = _graph(be); paths = []
        def dfs(p, c):
            if len(p) == 8: paths.append((c, list(p))); return
            for nb in adj[p[-1]]:
                if nb not in p: p.append(nb); dfs(p, c + w[(min(p[-2],nb),max(p[-2],nb))] + node[nb]); p.pop()
        for s0 in adj: dfs([s0], node[s0])
        paths.sort(); L = logical("H3")
        for c, p in paths[:30]:
            for s in range(4):
                t = transpile(L, be, optimization_level=3, initial_layout=p, seed_transpiler=s); r = pack(t); e = esp(t, be, r["output_qubits"])
                if e > best[0]: best = (e, r)
    return best[1]
