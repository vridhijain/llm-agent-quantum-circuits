import numpy as np, importlib
from qiskit.quantum_info import Operator, Statevector
def L(n): return importlib.import_module(n).build()
def ghz(n):
    v=np.zeros(2**n,complex); v[0]=v[-1]=2**-.5; return v
def fid(qc,t): return abs(np.vdot(t,Statevector(qc).data))**2
print(fid(L('t01_ghz5'),ghz(5)))
q=L('t02_ghz12_line'); print(fid(q,ghz(12)), q.depth(lambda i:i.operation.num_qubits==2))
def w(n):
    v=np.zeros(2**n,complex)
    for i in range(n): v[1<<i]=n**-.5
    return v
print(fid(L('t03_w5'),w(5)),fid(L('t04_w8_line'),w(8)))
def F(n,inv=False):
    N=2**n; j,k=np.meshgrid(range(N),range(N)); s=-1 if inv else 1
    return np.exp(s*2j*np.pi*j*k/N).T/np.sqrt(N)  # [k,j]
def eq(A,B): return abs(np.trace(A.conj().T@B))/A.shape[0]
print(eq(F(5),Operator(L('t05_qft5')).data))
n=6;N=64;R=np.zeros((N,N))
for x in range(N): R[int(format(x,'06b')[::-1],2),x]=1
print(eq(R@F(6),Operator(L('t06_qft6_noswap')).data), 'swap' in L('t06_qft6_noswap').count_ops())
print(eq(F(4,True),Operator(L('t07_iqft4')).data))
p=Statevector(L('t08_grover4')).probabilities(); print(p[11])
p=Statevector(L('t09_grover3_two')).probabilities(); print(p[5]+p[6])
from scipy.linalg import expm
X=np.array([[0,1],[1,0]]);Z=np.diag([1,-1]);I=np.eye(2)
def op(m,i,n=4):
    r=np.array([[1]])
    for k in range(n): r=np.kron(m if k==i else I,r)
    return r
C=sum(op(Z,i)@op(Z,j) for i,j in [(0,1),(1,2),(2,3),(3,0),(0,2)])
B=sum(op(X,i) for i in range(4))
psi=np.ones(16)/4; psi=expm(-1j*.7*B)@expm(-1j*.4*C)@psi
print(fid(L('t10_qaoa4'),psi))
