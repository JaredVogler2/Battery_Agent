from duque_source import ARCHIVES,Tail,zipfile,chunk
from pathlib import Path
import zlib,hashlib,struct,scipy.io as io
A=650457
p=Path(f'../../replication/{A}.dir')
with zipfile.ZipFile(Tail(p.read_bytes(),ARCHIVES[A][0])) as z:
 f=next(i for i in z.infolist() if 'HPPC' in i.filename)
target=Path(f.filename).name
if not Path(target).exists():
 raw=chunk(A,f.header_offset,f.compress_size+256)
 nl,ne=struct.unpack_from('<HH',raw,26)
 assert raw[30:30+nl].decode()==f.filename
 start=30+nl+ne
 data=zlib.decompress(raw[start:start+f.compress_size],-15)
 assert f.CRC==zlib.crc32(data) and len(data)==f.file_size
 Path(target).write_bytes(data)
 Path('samref.txt').write_text(str((f.filename,A,f.header_offset,f.compress_size,f.file_size,f.CRC,hashlib.sha256(data).hexdigest())))
print(io.whosmat(target))
for k,v in io.loadmat(target).items():
 if not k.startswith('_'):print(k,v.dtype.names)
