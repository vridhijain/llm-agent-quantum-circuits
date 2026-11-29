from search2 import *
from try12 import sa, ring
from buildc import forward
n=12; E=E12
run = make_beam(E, ring, n)
c,lay=sa(0)
g,seq=run(lay,width=100)
tq=forward(seq,lay)
print(tq.count_ops(), len(seq))
print(esp(tq,lay), check(tq,lay,n,E))
