# Noisy cross-check: Aer MPS simulator with NoiseModel.from_backend(FakeTorino) on a submission; Hellinger fidelity vs ideal.
import sys, json, importlib.util, warnings; warnings.filterwarnings("ignore")
import numpy as np
from qiskit import ClassicalRegister
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
from qiskit.quantum_info import hellinger_fidelity
task, path = sys.argv[1], sys.argv[2]
spec = importlib.util.spec_from_file_location("s", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r = m.build(); qc, oq = r["circuit"].copy(), r["output_qubits"]; n = len(oq)
ideal = {}
if task in ("T11", "H1"): ideal = {"0"*n: .5, "1"*n: .5}
elif task == "H3": ideal = {format(1 << i, f"0{n}b"): 1/n for i in range(n)}
cr = ClassicalRegister(n); qc.add_register(cr)
for i, p in enumerate(oq): qc.measure(p, cr[i])
sim = AerSimulator(noise_model=NoiseModel.from_backend(FakeTorino()), method="matrix_product_state")
c = sim.run(qc, shots=4000, seed_simulator=7).result().get_counts()
print(json.dumps({"task": task, "file": path, "hellinger": hellinger_fidelity(c, ideal) if ideal else None}))
