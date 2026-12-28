"""Optional offline replay of factual table extracts. Never fetches network data."""
import argparse
import csv
from hashlib import sha256
import io
from pathlib import Path
import xml.etree.ElementTree as ET
import zipfile

HERE = Path(__file__).resolve().parent
PATS = ('20210066715','20260062317','12100832','11251428','12113196','20230352654','20110219607','8709301','11345609')


def lines(rows):
    f = io.StringIO()
    csv.writer(f, lineterminator='\n').writerows(rows)
    return f.getvalue()


def verify(files, write=False):
    for name, s in files.items():
        f = HERE/name
        if write:
            f.write_text(s, encoding='utf-8')
        if f.read_text(encoding='utf-8') != s:
            raise ValueError(f'{name} disagrees with replay')


def read(name):
    with (HERE/name).open(encoding='utf-8') as f:
        return list(csv.DictReader(f))


def require(x):
    if not x:
        raise ValueError('check source version, schema and table alignment')


def number_rows(table, examples, controls=0):
    # In Justia some comparative labels span two rows.
    rows = [r for r in table if len(r)>1 and r[-1].replace('.','').isdigit()]
    require(len(rows)==examples+controls)
    for j, r in enumerate(rows,1):
        if j<=examples:
            require(r[0]==f'Example {j}')
        else:
            require(r[0]=='Comparative')
    return [[f'E{i}' if i<=examples else f'C{i-examples}',*r[1:]] for i,r in enumerate(rows,1)]


def extract(cache):
    import fitz
    from lxml import html
    out = {}
    hashes = [['source','component','sha256']]
    def record(name,key,b):
        hashes.append([name,key,sha256(b).hexdigest()])
    for n in PATS:
        d = html.fromstring((cache/(n+'.html')).read_bytes(), parser=html.HTMLParser(encoding='UTF-8'))
        for k in ('description','claims'):
            s = d.xpath(f'//*[@id="{k}"]')[0].text_content()
            require(len(s)>300)
            record(n+'.html',k+'_stripped',''.join(s.split()).encode())
        tabs = []
        for t in d.xpath('//table'):
            rows = [[' '.join(e.text_content().split()) for e in row.xpath('./entry')]
                    for row in t.xpath('.//row')]
            if rows:
                tabs.append(rows)
        with fitz.open(cache/(n+'.pdf')) as f:
            # Digest page image streams, ignoring volatile PDF container fields.
            image_digests = []
            for page in f:
                ims = page.get_images()
                require(len(ims)>0)
                for im in ims:
                    image_digests.append(sha256(f.xref_stream_raw(im[0])).digest())
            record(n+'.pdf',f'{len(f)}_pages_raw_images', b''.join(image_digests))
        if n=='20210066715':
            header = ['id','bed_mm','Ta_min','peak_C','Tb_min','high_min','wash_C',
                      'powder_g_per_L','min','Al_ratio_pct','surface_Li_pct','Al_probe_g_L',
                      'q_mAh_g','R_relative']
            out['nakayama.csv']=lines([header,*number_rows(tabs[0],27)])
        if n=='20260062317':
            header = ['id','water_g_per_g','min','add_Li_per100TM','CoAlZr',
                      'washed_BET_m2_g','washed_pores_cm3_g','mixing_pct','resid_Li_pct',
                      'washed_S_cm','BET_m2_g','pores_cm3_g','final_S_cm','chg_mAh_g',
                      'q_mAh_g','CE_pct','retention_pct']
            recipes = [('.5',5,1,0),('.5',5,1,0),('.5',30,1,0),('.5',5,5,1),
                       (1,5,1,0),(1,30,1,0),('.5',5,0,0),(1,30,5,1)] # written methods
            data=[header]
            for r,x,y in zip(recipes,number_rows(tabs[0],4,4),number_rows(tabs[1],4,4)):
                require(x[0]==y[0])
                data.append([x[0],*r,*x[2:],*y[1:]])
            out['hong.csv']=lines(data)
        if n=='12113196':
            h=['id','water_cake_pct','W_at_pct','q_mAh_g','R_relative']
            out['oda.csv']=lines([h,*number_rows(tabs[0],3,2)])
        if n=='12100832':
            h = ['table','id','Co_mol_pct','W_added_pct','W_eluted_pct',
                 'B_added_pct','B_eluted_pct','R_relative']
            a = [[1,*r] for r in number_rows(tabs[0],8,7)]
            b = [[4,f'C{i}',*r[1:]] for i,r in enumerate(number_rows(tabs[3],0,3),11)]
            out['goshima.csv']=lines([h,*a,*b])
        if n=='11251428':
            h = ['id','wash_C','mS_cm','BET_m2_g','R_relative','q_mAh_g']
            a,b = [number_rows(t,15,4) for t in tabs]
            out['conductivity.csv']=lines([h,*[[x[0],*x[-2:],*y[2:5]] for x,y in zip(a,b)]])
    with fitz.open(cache/'pritz.pdf') as f:
        s=''.join(''.join(page.get_text().split()) for page in list(f)[1:])
        require(all(z in s for z in ('≈12.2','≈11.6','4.6±0.35','2.8±0.15','6.4±0.2')))
        record('pritz.pdf','text_nospace_after_cover',s.encode())
    record('xu.xml','whole',(cache/'xu.xml').read_bytes())
    def load(part):
        if (cache/'xu.xlsx').exists():
            with zipfile.ZipFile(cache/'xu.xlsx') as z:
                payload=z.read(part)
        else:
            payload=(cache/Path(part).name).read_bytes()
        record('xu.xlsx',part,payload)
        return ET.fromstring(payload)
    ss=[''.join(s.itertext()) for s in load('xl/sharedStrings.xml')]
    sheet=load('xl/worksheets/sheet5.xml')
    cells={}
    for c in sheet.findall('.//{*}c'):
        v=c.find('{*}v')
        if v is not None:
            cells[c.get('r')]=ss[int(v.text)] if c.get('t')=='s' else v.text
    require(cells['A1']=='Figure 6a' and cells['K1']=='Figure 6c')
    data=[['C','min','Li_uptake_mg_g','t_over_qt_min_g_mg']]
    for a,b in zip('BCD','LMN'):
        require(cells[a+'4']=='qt' and cells[b+'4']=='t/qt')
        require(cells[a+'3']==cells[b+'3'])
        for i in map(str,range(5,14)):
            require(cells['A'+i]==cells['K'+i])
            data.append([cells[a+'3'],cells['A'+i],float(cells[a+i]),float(cells[b+i])])
    out['xu.csv']=lines(data)
    for name in ('../hartmann_kinetics.csv','../streams.csv'):
        record(name,'whole',(HERE/name).read_bytes())
    out['source_hashes.csv']=lines(hashes)
    return out


if __name__=='__main__':
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache',type=Path)
    ap.add_argument('--write',action='store_true')
    args=ap.parse_args()
    verify(extract(args.cache),args.write)
