import math
from qiskit import QuantumCircuit
from qiskit.quantum_info import Operator
from qiskit_ibm_runtime.fake_provider import FakeTorino

def esp(circ, target, out_phys):
    logp = 0.0
    for inst in circ.data:
        name = inst.operation.name
        if name in ("barrier", "delay"):
            continue
        qargs = tuple(circ.find_bit(q).index for q in inst.qubits)
        err = target[name][qargs].error or 0.0   # KeyError => illegal gate/edge
        if err >= 1.0:
            return 0.0
        logp += math.log(1 - err)
    for q in out_phys:
        re_ = target["measure"][(q,)].error or 0.0
        if re_ >= 1.0:
            return 0.0
        logp += math.log(1 - re_)
    return math.exp(logp)

def edge_list(target):
    return sorted({tuple(sorted(k)) for k in target["cz"].keys()})

if __name__ == "__main__":
    # identity check for H = RZ(pi/2) SX RZ(pi/2) up to phase
    qc = QuantumCircuit(1); qc.rz(math.pi/2,0); qc.sx(0); qc.rz(math.pi/2,0)
    qh = QuantumCircuit(1); qh.h(0)
    print("H decomposition equal up to phase:", Operator(qc).equiv(Operator(qh)))
