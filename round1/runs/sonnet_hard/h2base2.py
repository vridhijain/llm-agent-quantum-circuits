from h2base import *
import sys
best=0
for s in range(100,160):
    t=transpile(logical(),target=T,optimization_level=3,seed_transpiler=s)
    outs=[t.layout.final_index_layout()[i] for i in range(8)]
    e=esp(t,outs)
    if e>best: best=e; print(s,e,t.count_ops(),flush=True)
