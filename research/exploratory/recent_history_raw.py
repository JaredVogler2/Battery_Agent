"""Independent cumulative meter validation of per-window ambiguity bounds."""
from recent_history import *
from hashlib import sha256
manifest={}
for line in (base.parent/'chemistry.tsv').read_text().splitlines():
    digest,size,name=line.split('\t')
    manifest[Path(name).name]=digest,int(size),Path('/workspace/scratch/transfer-search',name)
def read(info):
    digest,size,path=manifest[info['record']]
    raw=path.read_bytes()
    assert len(raw)==size and sha256(raw).hexdigest()==digest
    trim=int(info['trimmed_bytes'])
    if trim: assert raw[trim:].startswith(raw[:trim])
    start=raw.index(b'~Time[',trim)
    header=raw[start:raw.index(b'\r\n',start)].split(b'\t')
    assert header[6]==b'Line' and header[8]==b'U[V]' and header[15]==b'Wh[Wh]'
    starts=[];ends=[];last=0
    data=raw[start:].splitlines()[1:]
    for r in data:
        z=r.split(b'\t')
        step=int(z[6])
        if step!=last and last in (65,68,76):
            starts.append((D(old[8].decode()), D(old[15].decode())))
        if step!=last and last in (66,74):ends.append(D(old[15].decode()))
        old=z
        last=step
    assert len(starts)==len(ends)==21
    rows=[(v,wh-end,wh-ends[-1])for (v,wh),end in zip(starts,ends)]
    return rows
errors=[]
g=dict(histories())
for info in load('chemistry_tests'):
    if info['model']!='HAIDI':continue
    key=info['model'],int(info['chamber']),info['cell']
    raw=read(info)
    for orig,meas in zip(g[key],raw):
        assert orig[0]==meas[0]
        assert all(abs(x-y)<D('1e-8')for x,y in zip(orig,meas))
    for L in range(1,7):
        allgap=[]
        overlap=[]
        for i,j in combinations(range(L-1,21),2):
            ok=all(abs(raw[i-d][0]-raw[j-d][0])<=D('.002')for d in range(L))
            if not ok: continue
            allgap.append(abs(raw[j][2]-raw[i][2])/2)
            e1=[raw[i-d][1] for d in range(1,L)]
            e2=[raw[j-d][1] for d in range(1,L)]
            ok=all(99*max(x,y)<=101*min(x,y)for x,y in zip(e1,e2))
            if ok:overlap.append(abs(raw[j][2]-raw[i][2])/2)
        assert len(allgap)==len(overlap)
        obs=max(allgap,default=D(0))
        orig=max((abs(g[key][i][2]-g[key][j][2])/2 for i,j in combinations(range(L-1,21),2)
                 if all(abs(g[key][i-d][0]-g[key][j-d][0])<=D('.002')for d in range(L))),default=D(0))
        errors.append(abs(obs-orig))
print('raw',len(errors),max(errors))
