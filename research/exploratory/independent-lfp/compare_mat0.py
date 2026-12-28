from pathlib import Path
from scipy.io import loadmat
import csv,numpy as np
for file in sorted(Path('.').glob('*HPPC.csv')):
 M=loadmat(next(Path('.').glob(file.name[:6]+'*HPPC.mat')),simplify_cells=True)['meas']
 x=list(csv.reader(file.open()))[17:]
 assert len(M['Time'])+15==len(x)
 for idx,key in [(8,'Voltage'),(9,'Current'),(10,'Battery_Temp_degC'),(11,'Ah')]:
  assert np.array_equal([float(r[idx]) for r in x[15:]],M[key])
 assert np.array_equal(M['Power'],M['Voltage']*M['Current'])
 assert not M['Wh'].any()
 print(file, len(x),len(M['Time']),len(M['Wh']),x[-1][12],len(set(z[12]for z in x)))
