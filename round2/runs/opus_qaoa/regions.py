from search import *
import itertools
def cycles12():
    cyc=set()
    def dfs(path, s):
        u=path[-1]
        if len(path)==12:
            if s in ADJ[u]: cyc.add(frozenset(path))
            return
        for v in ADJ[u]:
            if v>s and v not in path: dfs(path+[v], s)
    for s in range(133): dfs([s], s)
    return cyc
if __name__=="__main__":
    C=cycles12()
    res=[]
    for c in C:
        ro=sum(RO[q] for q in c); 
        cz=[W[(a,b)] for a in c for b in c if (a,b) in W and a<b]
        sx=sum(SX[q] for q in c)
        res.append((ro+26*sum(cz)/len(cz)+7*sx, ro, sum(cz)/len(cz), sorted(c)))
    res.sort()
    for r in res[:10]: print([round(x,4) for x in r[:3]], r[3])
    print(len(C))
