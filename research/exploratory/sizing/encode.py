from rate_collapse import *
from bisect import bisect
import json
ds,a,b,blocks,_ = read(Path('/workspace/scratch/li_source.xlsx'))
edges=squared_edges(ds)
y=[mean(pair[i]) for i in (0,1) for pair in blocks[:6]]
for p in [1,2]:
 trial=json.loads(POSITIONS.read_text(),parse_float=Q)[str(p)]
 h=trial['shift']
 steps =list(zip(trial["levels"],trial["heights"]))
 info=[]
 for arm,W in enumerate((a,b)):
  g=[Q(1),h][arm]
  cuts=sorted({(t/(r*g))**2 for r in R for t,w in steps})
  plan=json.loads(Path('pattern.json').read_text())[arm]
  choice={}
  if p==2:
   import inspect
   if not arm:exec(inspect.getsource(witness).replace("return basis","return groups,sol"),globals())
   groups,sol=witness(edges,W,p,g,steps,y[arm*6:(arm+1)*6])
   seen=iter(groups)
  for j,c in enumerate(W):
   if not c:continue
   lo,hi=edges[j]**p,edges[j+1]**p
   grid=[v for v in cuts if lo<v<hi]
   q=[0]*(1+len(grid))
   if p==1:
    for enum,weight in plan[str(j)]:
     x=lo+(hi-lo)*Q(enum,10**10)
     q[bisect(grid,x)] +=weight
   else:
    group=next(seen)
    assert len(q)==len(group)
    q=[max(0,round(float(sol.x[t])*SCALE)) for t in group]
   if not sum(q):raise ValueError()
   if sum(x>0 for x in q)==1:q=[int(v>0) for v in q]
   if any(q[1:]):choice[str(j)]=q
  info.append(choice)
 Path(f'choices{p}.json').write_text(json.dumps(info))
