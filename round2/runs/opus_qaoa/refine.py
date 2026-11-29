import numpy as np
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from assemble import prep_from_zero, to_zero, emit_u
def gate_mat(ins):
    return Operator(ins.operation).data
def refine(qc, outq):
    """Re-synthesize every 1q run (min sx), using |0> input knowledge for first runs and |0> output for ancilla last runs."""
    nq = qc.num_qubits
    outq = set(outq)
    runs = {q: np.eye(2, dtype=complex) for q in range(nq)}
    started = [False]*nq
    touched = [False]*nq
    new = QuantumCircuit(nq)
    for ins in qc.data:
        qs = [qc.find_bit(x).index for x in ins.qubits]
        if len(qs) == 1:
            runs[qs[0]] = gate_mat(ins) @ runs[qs[0]]; touched[qs[0]] = True
        else:
            for q in qs:
                if not started[q]: prep_from_zero(new, runs[q], q); started[q] = True
                else: emit_u(new, runs[q], q)
                runs[q] = np.eye(2, dtype=complex)
                touched[q] = True
            new.append(ins.operation, qs)
    for q in range(nq):
        if not touched[q]: continue
        U = runs[q]
        if not started[q]:
            prep_from_zero(new, U, q) if q in outq else None
            if q in outq: pass
        elif q in outq: emit_u(new, U, q)
        else: to_zero(new, U, q)
    return new
