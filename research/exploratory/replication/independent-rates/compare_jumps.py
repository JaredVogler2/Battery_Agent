import pandas as pd,numpy as np
ind=pd.read_csv('local_temp_all.csv')
a=pd.read_csv('/workspace/Battery_Agent/projects/ageing/results/shared_jumps.csv')
print(a[a.gt2>0].to_string(index=False))
print(a.groupby(['cohort','rate']).agg(any1=('gt1',lambda g:(g>0).sum()),any2=('gt2',lambda g:(g>0).sum()),any3=('gt3',lambda g:(g>0).sum())))
b=a[a.cohort=='primary'].rename(columns={'role':'role_name','cycle':'visit'})
b['role']=b['rate'].map({'half':0,'one':1,'two':2})
z=b.merge(ind,on=['cell','visit','role'],validate='one_to_one')
print('independent',len(z),'counts mismatch',sum(z.step1!=z.gt1),sum(z.step2!=z.gt2),sum(z.step3!=z.gt3),'max discrepancy',abs(z.maximum-abs(z.peak_delta_C)).max(),'duration difference',sum(abs(z.seconds-z.peak_dt_s)>1e-6))
