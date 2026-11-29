import sys, time
from search import *
ring = [4,5,6,7,8,17,27,26,25,24,23,16]
n=12; E=E12
D = bfs_dist(ring)
def lcost(lay):
    return sum(D[lay[i]][lay[j]]**2 for i,j in E)
def sa(seed):
    rng = random.Random(seed)
    lay = ring[:]; rng.shuffle(lay)
    c = lcost(lay); T=3.0
    for it in range(20000):
        i,j = rng.sample(range(n),2)
        lay[i],lay[j]=lay[j],lay[i]
        c2=lcost(lay)
        if c2<=c or rng.random()<math.exp((c-c2)/T): c=c2
        else: lay[i],lay[j]=lay[j],lay[i]
        T*=0.9997
    return c, lay
if __name__=="__main__":
  res=[]
  for s in range(6):
      c,lay=sa(s)
      t0=time.time()
      r=beam(lay,E,ring,width=int(sys.argv[1]),lam=float(sys.argv[2]))
      print(s,c,lay, len(r[1]) if r else None, r and round(r[0],4), round(time.time()-t0,1), flush=True)
