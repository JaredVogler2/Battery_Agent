"""Read the three GEIS_RDC tables from Rehm et al. DOI 10.14459/2024mp1762675.

Only these MATLAB 7.3 exports have been checked. Follow the nested table object
IDs and verify column, row and object counts before pairing. No MATLAB runtime.
"""
from pathlib import Path
from hashlib import file_digest
import numpy as np

FILES = {
    "HAKADI": ("HAKADI_Sh_Zh_18650E-1500.mat",
               "2a66aaa23474deb8c9c1f91e57d7a1eaf6ad9e9c885b6ad977a25e5a4c0eb95a"),
    "HAIDI": ("HAIDI_LFP18650-1800.mat", "fc00c8c5fecb6922bafd3deffc87467be772659d7a23812402e147b1db6b09ce"),
    "CY": ("CY_18650-12P-Na.mat", "56387196967f430ea34a4f1be415bd8cd0c300938951846e538beae9503b3fd0"),
}
SPECTRUM = ("f_Hz","Re_Z","Im_Z")
PULSE = ("Time_h","U_V","I_A")
OUT = Path(__file__).resolve().parents[1]/'results'


def check(path, digest):
    with path.open('rb') as f:
        if file_digest(f,'sha256').hexdigest()!=digest:
            raise ValueError(f'wrong source version for {path.name}')


def tables(h):
    """Each table has seven fields in the MCOS stream. Children precede parent."""
    mc = h['#subsystem#/MCOS'][0]
    if (len(mc)-5)%7:
        raise ValueError('MCOS length')
    def labels(i):
        return tuple(''.join(map(chr,h[r][:].ravel())) for r in h[mc[i]][:].ravel())
    def number(v):
        if v.shape!=(1,6) or tuple(v[0,:4])!=(3707764736,2,1,1) or v[0,5]!=1:
            raise ValueError('expected table')
        return int(v[0,4])
    root, = [k for k in h if not k.startswith('#')]
    metadata = {(cell,kind):number(h[root][cell][kind])
                for cell in h[root] for kind in h[root][cell]}
    nrows = (len(mc)-5)//7
    ordered = sorted(metadata.items(),key=lambda v:v[1])
    if len(ordered)!=6 or ordered[0][1]!=1:
        raise ValueError('unexpected top-level shape')
    for i,((cell,kind),outer) in enumerate(ordered):
        stop = ordered[i+1][1] if i+1<len(ordered) else nrows+1
        j = 2+7*(stop-2)
        if h[mc[j+2]][0,0]!=11 or kind not in ('GEIS_raw','timeseries_raw'):
            raise ValueError('unexpected parent')
        soc = [int(label.removesuffix('%')) for label in labels(j+3)]
        temp = [int(label.removeprefix('x').removesuffix('_GC').replace('_','-'))
                for label in labels(j+5)]
        # CY includes two additional labels omitted by the data README.
        reference = ([-10,0] if root=='data_CY_18650_12P' else []) + [10,20,25,30,35,45]
        if soc!=[5,10,15,30,45,60,75,80,85,90,95] or temp!=reference:
            raise ValueError((soc,temp))
        expected = iter(range(outer+1,stop))
        for T,column in zip(temp,h[mc[j]][:,0],strict=True):
            for s,ref in zip(soc,h[column][0],strict=True):
                obj = h[ref]
                if obj.shape==(1,1) and np.isnan(obj[0,0]):
                    continue
                child = number(obj)
                if child!=next(expected,None):
                    raise ValueError('inconsistent child ID')
                p = 2+7*(child-2)
                yield (cell,kind,T,s),p,labels(p+5)
        if next(expected,None) is not None:
            raise ValueError('unaccounted child')


def records(root,models=tuple(FILES),kind='GEIS_raw',counter=False):
    import h5py
    for model in models:
        name,digest = FILES[model]
        path = Path(root)/name
        check(path,digest)
        with h5py.File(path,'r') as h:
            mc = h['#subsystem#/MCOS'][0]
            for (cell,field,T,s),p,labels in tables(h):
                if field!=kind:
                    continue
                if labels[:3]!=(SPECTRUM if field=='GEIS_raw' else PULSE):
                    raise ValueError(labels)
                cols = [0,1,2]
                if counter:
                    cols.append(labels.index('Ah_step_discharge_Ah'))
                refs = h[mc[p]][:,0]
                values = [h[refs[i]][0] for i in cols]
                n = int(h[mc[p+2]][0,0])
                if not all(v.shape==(n,) for v in values):
                    raise ValueError((model,cell,T,s,n))
                good = np.logical_and.reduce([np.isfinite(v) for v in values])
                if not good.all():
                    if field!='GEIS_raw' or not good.any():
                        raise ValueError((model,cell,T,s,'missing samples'))
                    values = [v[good] for v in values]
                yield (model,cell,T,s,*values)


def spectra(root,models=tuple(FILES)):
    for m,c,T,s,f,x,y in records(root,models):
        if min(f)<=0 or np.any(np.diff(f)>=0):
            raise ValueError((m,c,T,s,'frequency order'))
        yield m,c,T,s,f,x,y
