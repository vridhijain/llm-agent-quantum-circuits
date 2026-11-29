import sys,pickle
from common import *
n=int(sys.argv[1]); lo=int(sys.argv[2]); hi=int(sys.argv[3]); E=E12 if n==12 else E20
best=0
for s in range(lo,hi):
    tc=transpile(textbook(n,E),be,optimization_level=3,seed_transpiler=s)
    outs=tc.layout.final_index_layout()[:n]
    used={tc.find_bit(x).index for ci in tc.data for x in ci.qubits}
    if len(used)>24: continue
    p=esp(tc,outs)
    if p>best:
        best=p; print(s,p,len(used),flush=True)
        pickle.dump((p,[(ci.operation.name,[tc.find_bit(x).index for x in ci.qubits],list(ci.operation.params)) for ci in tc.data],list(outs)),open(f'full{n}.pkl','wb'))
