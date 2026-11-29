import math
from common import *
cz,sx,ro=weights()
L=lambda e:-math.log(max(1-e,1e-12))
adj={}
for (a,b) in cz: adj.setdefault(a,[]).append(b); adj.setdefault(b,[]).append(a)
E=lambda a,b: L(cz[(min(a,b),max(a,b))])
SXC=[2,6,5,5,5,5,5,3]
best=[]
def rec(p):
    if len(p)==8:
        c=sum(L(ro[q]) for q in p)+sum(SXC[i]*L(sx[q]) for i,q in enumerate(p))
        c+=E(p[0],p[1])+sum(2*E(p[i],p[i+1]) for i in range(1,7))
        best.append((c,tuple(p))); return
    for n in adj[p[-1]]:
        if n not in p: rec(p+[n])
for q in adj: rec([q])
best.sort()
for c,p in best[:5]: print(math.exp(-c),p)
