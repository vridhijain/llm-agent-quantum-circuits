from common import *
for n,E in((12,E12),(20,E20)):
    best=0
    for s in range(20):
        tc=transpile(textbook(n,E),be,optimization_level=3,seed_transpiler=s)
        outs=tc.layout.final_index_layout()[:n]
        best=max(best,esp(tc,outs))
    print(n,best,flush=True)
