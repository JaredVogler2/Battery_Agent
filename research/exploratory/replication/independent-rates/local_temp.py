from local import *
t=[]
for case, vs in visits(temp=True).items():
 for z in vs:
  a=z[1];d=loadmat(files[a.record],simplify_cells=True)['meas']
  T=d['Battery_temp_DegC'];time=d['Time'];dt=np.abs(np.diff(T)); peak=np.argmax(dt)
  t.append(dict(cell=case,visit=a.cycle,n=len(T)-1,step1=np.sum(dt>1),step2=np.sum(dt>2),step3=np.sum(dt>3),maximum=max(dt),seconds=np.diff(time)[peak]))
t=pd.DataFrame(t).sort_values('step2',ascending=False)
t.to_csv('local_temp.csv',index=False)
print(t.head(10).to_string(index=False))
print('any above',[(i,sum(t[i]>0))for i in ['step1','step2','step3']])
