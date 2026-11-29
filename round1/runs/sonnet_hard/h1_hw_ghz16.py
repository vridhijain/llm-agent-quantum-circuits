import networkx as nx, math
from qiskit import QuantumCircuit, transpile
from qiskit_ibm_runtime.fake_provider import FakeTorino

S = [5, 6, 7, 8, 9, 17, 18, 27, 28, 29, 30, 31, 32, 33, 36, 37]

def build():
    T = FakeTorino().target
    G = nx.Graph()
    for (a, b), p in T['cz'].items():
        if a in S and b in S and p.error < 0.5:
            G.add_edge(a, b, w=-math.log(1 - p.error))
    tree = nx.minimum_spanning_tree(G, weight='w')
    root = S[len(S) // 2]
    qc = QuantumCircuit(133)
    qc.h(root)
    for p, c in nx.bfs_edges(tree, root):
        qc.h(c); qc.cz(p, c); qc.h(c)
    qc = transpile(qc, basis_gates=['cz', 'rz', 'sx', 'x'], optimization_level=3,
                   coupling_map=[list(e) for e in T['cz'].keys()], initial_layout=list(range(133)), seed_transpiler=1)
    # logical ordering: any (GHZ is symmetric)
    return {"circuit": qc, "output_qubits": list(S)}
