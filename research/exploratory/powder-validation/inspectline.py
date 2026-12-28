import pickle,fitz,numpy as np
p=pickle.load(open('small.pkl','rb'))
def segments(draw):
 lines=[]
 for item in draw['items']:
  op,*pts=item
  if op=='l':
   lines.append((pts[0].x,pts[0].y,pts[1].x,pts[1].y))
  elif op=='c':
   t=np.linspace(0,1,30)
   xy=np.stack(( (1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3 ),axis=-1)@np.array([[a.x,a.y] for a in pts])
   lines.extend(np.column_stack((xy[:-1],xy[1:])))
  else:raise Exception(op)
 return np.asarray(lines).T
def xs(s,y):
 x0,y0,x1,y1=s; m=(y0>y)!=(y1>y)
 return np.sort(x0[m]+(x1[m]-x0[m])*(y-y0[m])/(y1[m]-y0[m]))
segs=[segments(p[i]) for i in range(127,136)]
for y in [236.5,237,238,245,267,289,295,305,310,316,330,345,350,350.9,351.59]:
 print(y, [np.round(xs(s,y),3).tolist() for s in segs[:5]])
