import h5py,numpy as np,get,os
from pathlib import Path
def peek(f):
 print(list(f.keys()))
 for k in list(f.keys()):
  print(k,str(f[k]),list(f[k].attrs))
  if type(f[k])==h5py.Group:print('members',list(f[k].keys())[:10])
if __name__=='__main__':
 name,n=get.files[2]
 p=Path("sample.mat")
 if not p.exists():
  p.write_bytes(Path(name).open('rb').read(24*1024**2))
  with p.open('ab') as fp:fp.truncate(n)
 with h5py.File(p) as f:peek(f)
