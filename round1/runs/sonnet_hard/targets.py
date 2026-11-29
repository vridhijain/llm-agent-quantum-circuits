import numpy as np
from qiskit.quantum_info import Statevector
from qiskit import QuantumCircuit
TARGETS={}
g=np.zeros(2**16,complex); g[0]=g[-1]=2**-.5; TARGETS['h1_hw_ghz16']=g
w=np.zeros(2**8,complex)
for i in range(8): w[1<<i]=8**-.5
TARGETS['h3_hw_w8']=w
q=QuantumCircuit(8); q.h(range(8))
for a,b in [(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]: q.rzz(2*0.5,a,b)
for i in range(8): q.rx(0.5,i)
TARGETS['h2_hw_qaoa_cube']=Statevector(q).data
