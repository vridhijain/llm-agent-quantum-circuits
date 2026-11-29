import sys,random,pickle
from common import *
n=int(sys.argv[1]); size=int(sys.argv[2]); trials=int(sys.argv[3]); seeds=int(sys.argv[4])
E=E12 if n==12 else E20
b=run(n,E,size,trials,seeds,random.Random(int(sys.argv[5])))
f,u=check(b[1],b[2],n,E); print('fid',f,'used',u,'esp',b[0])
pickle.dump((b[0],[(ci.operation.name,[b[1].find_bit(x).index for x in ci.qubits],list(ci.operation.params)) for ci in b[1].data],b[2]),open(f'best{n}.pkl','wb'))
