import itertools, sys, time
CUBE=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
EV={ (1<<a)|(1<<b):i for i,(a,b) in enumerate(CUBE)}
FULL=(1<<12)-1
def cover_of(vals):
    c=0
    for v in vals:
        if v in EV: c|=1<<EV[v]
    return c
def popc(x): return bin(x).count('1')
def solve(n, edges, labeling, maxd):
    """edges: list of undirected (a,b) among wires 0..n-1. labeling: wire->logical."""
    moves=[(a,b) for a,b in edges]+[(b,a) for a,b in edges]  # (control,target)
    start=tuple(1<<labeling[w] for w in range(n))
    seen={}
    path=[]
    def dfs(vals,cov,d):
        unc=12-popc(cov)
        if unc==0: return True
        if unc>d: return False
        key=(vals,cov)
        if seen.get(key,-1)>=d: return False
        seen[key]=d
        slack=d-unc
        for c,t in moves:
            nv=vals[t]^vals[c]
            nc=cov|(1<<EV[nv]) if nv in EV else cov
            if nc==cov and slack==0: continue
            l=list(vals); l[t]=nv; nt=tuple(l)
            path.append((c,t))
            if dfs(nt,nc,d-1): return True
            path.pop()
        return False
    if dfs(start,cover_of(start),maxd): return list(path)
    return None
