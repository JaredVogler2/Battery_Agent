from local import *
t=[]
for case, vs in visits(temp=True).items():
 for z in vs:
  for role,a in enumerate(z):
   d=loadmat(files[a.record],simplify_cells=True)['meas']
   T=d['Battery_temp_DegC'];time=d['Time'];dt=np.abs(np.diff(T)); peak=np.argmax(dt)
   t.append(dict(cell=case,visit=z[1].cycle,role=role,n=len(T)-1,step1=np.sum(dt>1),step2=np.sum(dt>2),step3=np.sum(dt>3),maximum=max(dt),seconds=np.diff(time)[peak]))
t=pd.DataFrame(t).sort_values('step2',ascending=False)
t.to_csv('local_temp_all.csv',index=False)
print(t[t.step2>0].head(14).to_string(index=False))
print('any above',[(i,sum(t[i]>0))for i in ['step1','step2','step3']])
