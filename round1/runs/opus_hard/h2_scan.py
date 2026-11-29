import sys; sys.path.insert(0,'/home/claude/exp/runs/opus_hard')
from h2_opt import *
shape=[tuple(map(int,x.split('-'))) for x in sys.argv[1].split(',')]
rows=[]
for line in open(sys.argv[2]):
    if not line.startswith('D'): continue
    lab,mv=parse(line); s=sxcount(lab,mv,{})
    rows.append((s,line.strip()))
rows.sort()
print('sx counts',[r[0] for r in rows])
best=[]
for s,line in rows[:int(sys.argv[3])]:
    lab,mv=parse(line); r=embed(shape,lab,mv,{},1)
    best.append((r[0][0],s,r[0][1],line))
best.sort(reverse=True)
for b in best[:5]: print(b)
