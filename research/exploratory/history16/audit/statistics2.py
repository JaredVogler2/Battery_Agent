import pandas as pd
import numpy as np
d=pd.read_csv('summary.csv');L=d[d.kind=='L'];S=d[d.kind=='S'];M=S[S['median']]
for name,w in [('ALL S',S),('M',M),('ALL L',L)]:
 print(name,len(w))
 print(w.describe().T[['min','50%','max']].to_string())
print(L[['cell','soc','prev_current','prev_time','prev_duration','maxresidual','gap','offset','center','first','final','tdiff','right_err','qratio']].round(4).to_string(index=False))
for name,w in [('ALL',S),('M',M),('ALL L',L)]:
 print(name)
 print(w.groupby('cell').agg({'drift100':['min','median','max'],'pre5_range':'max','drift1s':['min','median','max'],'offset_valid':'sum','gap':['min','max'],'window':['min','max'],'first_i':['min','max'],'i0_ma':['min','median','max'],'right_err':['min','median','max']}).round(5).to_string())
if __name__=='__main__':
 for w in [M,S]:
  for k in ['E']+[k for k in M if k.startswith('alt_')]:
   print(len(w),k, [[e,(w[k]>e).sum(),(w.groupby(['cell','soc'])[k].min()>e).sum()]for e in (0,0.5,1,2,3)])
 print(M[['cell','soc','rep','baseline','base_change','pre5_range','drift100','drift1s','E','zdiff']].round(4).to_string(index=False))
 print(S.groupby('rep').agg({'z':'median','zdiff':'min','E':['min','max'],'pre5_range':'max'}))
 a=S.groupby(['cell','soc'])
 print('ranges')
 for k in ['z','dip','baseline','E','I','i0_ma']:
  print(k,(a[k].max()-a[k].min()).describe().to_string())
 print((a.z.last()-a.z.first()).describe())
