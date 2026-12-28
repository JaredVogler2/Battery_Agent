from structure15 import *
def see(a):
 if isinstance(a,h5py.Group):return 'g'
 if a.dtype==object:
  return 'refs: '+str([(f[x].shape if isinstance(f[x],h5py.Dataset) else 'struct') for x in a[:].flatten()][:12])
 z=a[:].flatten()
 return ''.join(chr(i) for i in z) if a.dtype==np.uint16 else str(z[:7])
mc=f['#subsystem#/MCOS'][:].flatten()
if __name__=='__main__':
 for j in [*range(0,19),*range(470,486),*range(2784,2798)]:
  try:
   a=f[mc[j]]; print(j,a.shape,a.dtype,a.attrs.get('MATLAB_class'),see(a))
  except Exception as e:print(j,str(e)[:60])
