CUBE=[(0,1),(1,2),(2,3),(3,0),(4,5),(5,6),(6,7),(7,4),(0,4),(1,5),(2,6),(3,7)]
EV={(1<<a)|(1<<b):i for i,(a,b) in enumerate(CUBE)}
vals=list(map(int,open('stA.txt').read().split()))
moves=[(i,i+1) for i in range(7)]+[(i+1,i) for i in range(7)]
cov0=0
for v in vals:
    if v in EV: cov0|=1<<EV[v]
best={}
def rec(v,cov,d,path):
    c=bin(cov).count('1')
    if c>best.get(len(path),(0,))[0]: best[len(path)]=(c,list(path))
    if d==0: return
    for a,b in moves:
        nv=v[b]^v[a]; l=list(v); l[b]=nv
        nc=cov|(1<<EV[nv]) if nv in EV else cov
        path.append((a,b)); rec(l,nc,d-1,path); path.pop()
rec(vals,cov0,6,[])
print(best)
