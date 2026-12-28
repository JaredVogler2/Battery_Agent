from rest_forecast import *
from statistics import fmean
import pickle
R=pickle.load(open('scores.pkl','rb'))
D=[r for r in R if r['status']=='ok' and r['direction']=='discharge']
def table(rows,keys,methods=METHODS):
 for key,b in groups(rows,*keys):
  cells=groups(b,'source','cell')
  def avg(k):
   return fmean(fmean(fmean(r[k] for r in c) for _,c in groups(cell,'file')) for _,cell in cells)
  print(*key,len(b),*(round(avg(k),5) for k in methods))
if __name__=='__main__':
 print(METHODS);table([r for r in D if r['T']==1000 and r['L']==4000],('cell','eps'))
 table([r for r in D if r['eps']==.5],('source','L','T'))
