from peek import *
f=h5py.File(get.files[2][0])
def summary(a):
 print(a.name, a.shape, a.dtype, a.attrs.get('MATLAB_class'), a[:].flatten()[:12] if a.dtype!=object else [f[x].name for x in a[:].flatten()[:6]])
data=f['data_HAKADI_Sh_Zh_18650E_1500']
if __name__=='__main__':
 for a in data['MRe032'].values():summary(a)
 for a in f['#subsystem#'].values():summary(a)
 print(len(f['#refs#']),list(f['#refs#'])[:5])
 for k in ['a','b','c','d','e','f','g','h','i','j','k','l','m','n','o','p','q','r','s','t','u']:
  if k in f['#refs#']:summary(f['#refs#'][k])
