import pandas as pd
def load(name):
 a=pd.read_csv('/workspace/Battery_Agent/projects/ageing/results/rates_'+name+'.csv').rename(columns={'cell':'case','x_Ah':'cap'})
 return a[a.cohort=='primary']if 'cohort'in a else a
P=pd.read_csv('prefix.csv').merge(load('contrast'),on=['case','cycle','cap'],validate='one_to_one')
print('contrast',len(P))
for s,p in [('span','spread_mV'),('lo','spread_lo'),('hi','spread_hi'),('error','residual_mV'),('err_min','error_hi'),('err_max','error_lo')]:print(s,p,abs(P[s]*1000-P[p]*(-1 if 'err' in s else 1)).max())
print('excludes mismatches',sum(P.excludes_line!= ((P.err_min>0)|(P.err_max<0))))
G=pd.read_csv('gaps.csv')
for table,pairs in [('retention',{'W':'Wh_pp','Q':'Ah_pp','Wlo':'Wh_lo_pp','Whi':'Wh_hi_pp','Qlo':'Ah_lo_pp','Qhi':'Ah_hi_pp'}),('parts',{'common':'rates_shared_Wh','tail':'rates_tail_Wh'})]:
 C=G.merge(load(table),on=['case','cycle'],validate='one_to_one')
 print(table,len(C),[(key,abs(C[key]-C[val]).max())for key,val in pairs.items()])
X=pd.read_csv('cross.csv')
X['rate']=X.arm.map({.5:'half',1:'one',2:'two'})
Z=X.merge(load('life'),on=['case','rate'],validate='many_to_one')
print('life',len(Z));print(load('life').rate.unique())
for t,g in Z.groupby('term'):
 m='Wh' if t=='W'else 'Ah'
 for a,b in [('first','low'),('prior','previous'),('confirmed','cross'),('confirm_next','known')]:
  print(t,a,sum(g[a]!=g[m+'_'+b+'_cycle']))
