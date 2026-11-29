from qiskit import QuantumCircuit

N = 3
MARKED = (5, 6)  # 5 = 101, 6 = 110
ITERATIONS = 1  # sin^2(3*asin(sqrt(2/8))) = 1 exactly


def _mcz(qc, qubits):
    *ctrls, tgt = qubits
    qc.h(tgt)
    qc.mcx(ctrls, tgt)
    qc.h(tgt)


def _phase_flip(qc, state):
    zero_bits = [q for q in range(N) if not (state >> q) & 1]
    qc.x(zero_bits)
    _mcz(qc, list(range(N)))
    qc.x(zero_bits)


def build():
    qc = QuantumCircuit(N)
    qc.h(range(N))
    for _ in range(ITERATIONS):
        for s in MARKED:
            _phase_flip(qc, s)
        # diffusion operator
        qc.h(range(N))
        qc.x(range(N))
        _mcz(qc, list(range(N)))
        qc.x(range(N))
        qc.h(range(N))
    return qc
