import sys, time, pickle; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
import numpy as np
from sxred import *
from sxgreedy import greedy
import h3_hw_w8 as m
r=m.build(); qc=r['circuit']; outs=r['output_qubits']
ops,th=from_native(qc,list(outs)); ops,th=normalize(ops,th)
t=np.zeros(256,complex)
for k in range(8): t[1<<k]=1/np.sqrt(8)
c=Circ(8,ops); print('start',c.loss(th,t)[0],sum(o[0]=='sx' for o in ops))
ops,th=greedy(ops,th,t,8,tries=8)
print('final sx',sum(o[0]=='sx' for o in ops))
pickle.dump((ops,th,outs),open('h3_red.pkl','wb'))
