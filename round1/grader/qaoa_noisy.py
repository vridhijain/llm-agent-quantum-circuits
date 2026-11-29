# Noisy expected cut value <C> (C = # cut edges) on FakeTorino noise model vs ideal; ratio = noisy/ideal. Independent of ESP.
import sys, json, importlib.util, warnings; warnings.filterwarnings("ignore")
import numpy as np
from qiskit import ClassicalRegister
from qiskit_ibm_runtime.fake_provider import FakeTorino
from qiskit_aer import AerSimulator
from qiskit_aer.noise import NoiseModel
sys.path.insert(0, __import__("os").path.dirname(__import__("os").path.abspath(__file__)))
task, path = sys.argv[1], sys.argv[2]
E = [(i, (i+1) % 6) for i in range(6)] if task == "T12" else [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
n = 6 if task == "T12" else 8; g, b = (0.6, 0.3) if task == "T12" else (0.5, 0.25)
spec = importlib.util.spec_from_file_location("s", path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
r = m.build(); qc, oq = r["circuit"].copy(), r["output_qubits"]
cut = lambda x: sum(((x >> i) & 1) != ((x >> j) & 1) for i, j in E)
# ideal
N = 2**n; zz = np.array([sum((1-2*((x>>i)&1))*(1-2*((x>>j)&1)) for i,j in E) for x in range(N)])
psi = np.exp(-1j*g*zz)*np.ones(N)/np.sqrt(N); rx = np.array([[np.cos(b),-1j*np.sin(b)],[-1j*np.sin(b),np.cos(b)]]); U = np.array([[1]])
for _ in range(n): U = np.kron(U, rx)
p = np.abs(U@psi)**2; ideal = float(sum(p[x]*cut(x) for x in range(N)))
cr = ClassicalRegister(n); qc.add_register(cr)
for i, q in enumerate(oq): qc.measure(q, cr[i])
c = AerSimulator(noise_model=NoiseModel.from_backend(FakeTorino()), method="matrix_product_state").run(qc, shots=4000, seed_simulator=7).result().get_counts()
noisy = sum(v*cut(int(k, 2)) for k, v in c.items())/4000
rand = len(E)/2
print(json.dumps({"task": task, "file": path, "ideal_C": ideal, "noisy_C": noisy, "random_C": rand,
                  "retained_gain": (noisy - rand)/(ideal - rand)}))
