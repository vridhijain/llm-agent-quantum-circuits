import importlib.util, sys, numpy as np, itertools
from qiskit.quantum_info import Statevector, Operator
from scipy.linalg import expm
D="/home/claude/exp/runs/opus_agent/"
def load(name):
    spec=importlib.util.spec_from_file_location(name,D+name+".py"); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m.build()
def fid(qc,t):
    t=np.array(t,dtype=complex); t/=np.linalg.norm(t)
    return abs(np.vdot(t,Statevector(qc).data))**2
def ufid(qc,U):
    V=Operator(qc).data; d=U.shape[0]; return abs(np.trace(U.conj().T@V))/d
def basic(qc,n):
    assert qc.num_qubits==n and qc.num_clbits==0
    ops=qc.count_ops(); assert 'measure' not in ops and 'reset' not in ops, ops
    return ops
def F(n,sign=1):
    N=2**n; return np.array([[np.exp(sign*2j*np.pi*j*k/N) for j in range(N)] for k in range(N)])/np.sqrt(N)
def R(n):
    N=2**n; P=np.zeros((N,N))
    for x in range(N):
        y=int(format(x,f'0{n}b')[::-1],2); P[y,x]=1
    return P
t=np.zeros(32);t[0]=t[31]=1;q=load("t01_ghz5");print("T01",basic(q,5),fid(q,t))
q=load("t02_ghz12_line");t=np.zeros(4096);t[0]=t[4095]=1;print("T02",basic(q,12),fid(q,t))
for inst in q.data:
    qs=[q.find_bit(b).index for b in inst.qubits]
    assert len(qs)<=2; 
    if len(qs)==2: assert abs(qs[0]-qs[1])==1
from qiskit.converters import circuit_to_dag
q2=q.copy_empty_like()
for inst in q.data:
    if len(inst.qubits)==2: q2.append(inst)
print(" 2q depth",q2.depth())
for name,n in [("t03_w5",5),("t04_w8_line",8)]:
    q=load(name);t=np.zeros(2**n)
    for i in range(n): t[1<<i]=1
    print(name,basic(q,n),fid(q,t))
    sv=Statevector(q).data; print(" amps",np.round(sv[[1<<i for i in range(n)]],5))
    for inst in q.data:
        qs=[q.find_bit(b).index for b in inst.qubits]; assert len(qs)<=2
        if len(qs)==2: assert abs(qs[0]-qs[1])==1
q=load("t05_qft5");print("T05",basic(q,5),ufid(q,F(5)))
q=load("t06_qft6_noswap");print("T06",basic(q,6),ufid(q,R(6)@F(6)))
q=load("t07_iqft4");print("T07",basic(q,4),ufid(q,F(4).conj().T))
q=load("t08_grover4");p=np.abs(Statevector(q).data)**2;print("T08",basic(q,4),p[11])
q=load("t09_grover3_two");p=np.abs(Statevector(q).data)**2;print("T09",basic(q,3),p[5]+p[6])
# T10
Z=np.diag([1,-1]);X=np.array([[0,1],[1,0]]);I=np.eye(2)
def op(d,n):
    m=np.array([[1]])
    for i in reversed(range(n)): m=np.kron(m,d.get(i,I))
    return m
def qaoa(n,E,g,b):
    C=sum(op({i:Z,j:Z},n) for i,j in E); B=sum(op({i:X},n) for i in range(n))
    plus=np.ones(2**n)/np.sqrt(2**n); return expm(-1j*b*B)@expm(-1j*g*C)@plus
q=load("t10_qaoa4");print("T10",basic(q,4),fid(q,qaoa(4,[(0,1),(1,2),(2,3),(3,0),(0,2)],0.4,0.7)))
