import math, heapq
from qiskit import QuantumCircuit
from qiskit_ibm_runtime.fake_provider import FakeTorino

NODES=[5, 6, 7, 8, 17, 18, 27, 28, 29, 30, 31, 32, 33, 37, 51, 52]

def build():
    t=FakeTorino().target
    L=lambda e:-math.log(max(1-e,1e-12))
    S=set(NODES)
    ew={}
    for (a,b),p in t['cz'].items():
        if a in S and b in S: ew[(a,b)]=L(p.error)
    adj={q:[] for q in S}
    for (a,b) in ew: adj[a].append(b)
    root=max(S,key=lambda q:t['sx'][(q,)].error)  # root needs only 1 sx
    # Prim MST from root
    parent={root:None}; order=[root]
    h=[(ew[(root,n)],root,n) for n in adj[root]]; heapq.heapify(h)
    while h:
        w,p,n=heapq.heappop(h)
        if n in parent: continue
        parent[n]=p; order.append(n)
        for m in adj[n]:
            if m not in parent: heapq.heappush(h,(ew[(n,m)],n,m))
    qc=QuantumCircuit(133)
    def H(q):
        qc.rz(math.pi/2,q); qc.sx(q); qc.rz(math.pi/2,q)
    qc.sx(root); qc.rz(math.pi/2,root)   # H|0> up to global phase
    for n in order[1:]:
        qc.sx(n); qc.rz(math.pi/2,n)        # H|0>
        qc.cz(parent[n],n)
        H(n)
    # logical order: root first then BFS order (any order is fine for GHZ)
    return {"circuit":qc,"output_qubits":order}
