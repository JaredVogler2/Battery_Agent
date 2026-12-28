from readraw import *
r=extract('aed4045_data_s1.xlsx',4)
for name,wt,(_,a,b,_,c,d,e),pts in [('NFM',15,'U V W X Y Z AA'.split(),('AC','AF')),('NVP',10,'AH AI AJ AK AL AM AN'.split(),('AP','AR')),('NMT',10,'AS AT AU AV AW AX AY'.split(),('BA','BC'))]:
 print(name)
 ll,uu=[],[]
 for i,n in enumerate((1,4,20,50,100),4):
  q0,q1,x,y,z=[r[m][i] for m in (a,c,b,d,e)]
  ll.append((y-.005)/(z+.005)-1);uu.append((y+.005)/(z-.005)-1)
  print(n,q0-r[pts[0]][n+3],q1-r[pts[1]][n+3],y/z-1,x/q0,z/q1,wt/85/(y/z-1), 'meanV',z/q1*(wt/85/(y/z-1)+wt/85))
 print('intersection',max(ll),min(uu))
