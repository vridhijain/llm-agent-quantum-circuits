import sys, pickle, importlib.util
from drive import *
def write(qc, lay, fname, n, E, header):
    gates = []
    for ins in qc.data:
        nm = ins.operation.name
        qs = [qc.find_bit(x).index for x in ins.qubits]
        if nm == 'rz': gates.append(('rz', float(ins.operation.params[0]), qs[0]))
        elif nm in ('sx', 'x'): gates.append((nm, qs[0]))
        elif nm == 'cz': gates.append(('cz', qs[0], qs[1]))
        else: raise ValueError(nm)
    src = '''"""%s"""
from qiskit import QuantumCircuit

OUTPUT_QUBITS = %r
GATES = %r


def build():
    qc = QuantumCircuit(133)
    for g in GATES:
        if g[0] == 'rz':
            qc.rz(g[1], g[2])
        elif g[0] == 'sx':
            qc.sx(g[1])
        elif g[0] == 'x':
            qc.x(g[1])
        elif g[0] == 'cz':
            qc.cz(g[1], g[2])
    return {"circuit": qc, "output_qubits": list(OUTPUT_QUBITS)}
''' % (header, list(lay), gates)
    open(fname, 'w').write(src)
    spec = importlib.util.spec_from_file_location('m', fname); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    out = m.build()
    f, nt = check(out['circuit'], out['output_qubits'], n, E)
    p = esp(out['circuit'], out['output_qubits'])
    print(fname, 'fid', f, 'touched', nt, 'ESP', p, out['circuit'].count_ops())
    return p, f
if __name__ == "__main__":
    pk, fname, n = sys.argv[1], sys.argv[2], int(sys.argv[3])
    E = {12: E12, 20: E20}[n]
    best = pickle.load(open(pk, 'rb'))
    p, lay, r, nodes = best
    pp, qc = evaluate(r, lay, nodes)
    write(qc, lay, fname, n, E, "QAOA MaxCut n=%d on FakeTorino: phase-polynomial CNOT network found by beam search (hardcoded)." % n)
