from qiskit import QuantumCircuit

N = 4
MARKED = 11  # binary 1011: q3=1, q2=0, q1=1, q0=1
ITERATIONS = 3  # optimal for N=16, M=1: 3 iterations give P ~ 0.961


def _mcz(qc, qubits):
    # multi-controlled Z on the given qubits (last one is the target)
    *ctrls, tgt = qubits
    qc.h(tgt)
    qc.mcx(ctrls, tgt)
    qc.h(tgt)


def build():
    qc = QuantumCircuit(N)
    qc.h(range(N))
    zero_bits = [q for q in range(N) if not (MARKED >> q) & 1]
    for _ in range(ITERATIONS):
        # oracle: phase flip on |MARKED>
        qc.x(zero_bits)
        _mcz(qc, list(range(N)))
        qc.x(zero_bits)
        # diffusion operator
        qc.h(range(N))
        qc.x(range(N))
        _mcz(qc, list(range(N)))
        qc.x(range(N))
        qc.h(range(N))
    return qc
