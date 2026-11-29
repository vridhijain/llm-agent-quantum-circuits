import math, heapq
from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

def make(n):
    tg = FakeTorino().target
    N = 133
    ro = {q: (tg['measure'][(q,)].error or 0.0) for q in range(N)}
    sxe = {q: (tg['sx'][(q,)].error or 0.0) for q in range(N)}
    cz = {}
    for (a,b),p in tg['cz'].items():
        cz[(a,b)] = cz[(b,a)] = p.error or 0.0
    adj = {q: [] for q in range(N)}
    for (a,b) in cz: adj[a].append(b)
    w = lambda e: -math.log(max(1-e,1e-9))
    # node cost: readout + 2 sx (H pre/post); edge cost: cz
    nc = {q: w(ro[q]) + 2*w(sxe[q]) for q in range(N)}
    ec = {k: w(v) for k,v in cz.items()}
    best = None
    for root in range(N):
        inT = {root}; tot = w(ro[root]) + w(sxe[root]); par = {root: None}; order=[root]
        while len(inT) < n:
            c = None
            for u in inT:
                for v in adj[u]:
                    if v in inT: continue
                    cost = ec[(u,v)] + nc[v]
                    if c is None or cost < c[0]: c = (cost,u,v)
            if c is None: break
            tot += c[0]; inT.add(c[2]); par[c[2]] = c[1]; order.append(c[2])
        if len(inT) == n and (best is None or tot < best[0]): best = (tot, order, par)
    return best

def build_n(n):
    tot, order, par = make(n)
    qc = QuantumCircuit(133)
    r = order[0]
    qc.rz(math.pi/2, r); qc.sx(r); qc.rz(math.pi/2, r)  # H
    for v in order[1:]:
        p = par[v]
        # CNOT(p->v) = H(v) CZ H(v)
        qc.rz(math.pi/2, v); qc.sx(v); qc.rz(math.pi/2, v)
        qc.cz(p, v)
        qc.rz(math.pi/2, v); qc.sx(v); qc.rz(math.pi/2, v)
    return {"circuit": qc, "output_qubits": list(order)}

def build():
    return build_n(100)
