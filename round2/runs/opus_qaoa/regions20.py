from search import *
from regions import cycles12
def dbl():
    C=[frozenset(c) for c in cycles12()]
    out=[]
    for i in range(len(C)):
        for j in range(i+1,len(C)):
            if len(C[i]&C[j])>=2:
                u=C[i]|C[j]
                out.append(sorted(u))
    return out
if __name__=="__main__":
    for u in dbl():
        ro=sorted(RO[q] for q in u)
        cz=[W[(a,b)] for a in u for b in u if (a,b) in W and a<b]
        print(len(u), round(sum(ro[:20]),4), round(sum(cz)/len(cz),4), u, [(v,round(RO[v],3)) for q in u for v in ADJ[q] if v not in u and RO[v]<0.02])
