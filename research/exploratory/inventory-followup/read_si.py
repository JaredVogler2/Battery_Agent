"""Check Figshare copy and read endpoint coordinates on the printed axes.

Only for this exact SI PDF. No cell balance, scoring or charge inference.
Relies on visual identification of which traces and axes below.
"""
from pathlib import Path
from csv import writer
from hashlib import sha256,md5
import json,sys
from pypdf import PdfReader

root=Path(__file__).resolve().parent
a=json.loads((root/'article.json').read_text())
f,=a['files']
assert a['doi']=='10.1021/acs.nanolett.3c01890.s001' and a['version']==1
assert f['id']==41556641
pdf=root/f['name']
data=pdf.read_bytes()
assert len(data)==f['size']==1832866
assert md5(data).hexdigest()==f['computed_md5']==f['supplied_md5']=='b55c01a69adf819e133225724cd52ad2'
assert sha256(data).hexdigest()=='a2a50c52b5f5ccbe9f57e296bfc0a9108fe612cc47906cda21a64505dc0125be'

axes={
 5:(100,2,{0:'S1 OCV to 1.5 V',1:'S1 1.5 V to recharge'}),
 9:(200,18,{0:'S5a gray initial charge',1:'S5a gray initial discharge',16:'S5b gray pre-discharge',17:'S5b gray subsequent charge'}),
 10:(400,3,{0:'S6 black initial downward',1:'S6 black initial upward',2:'S6 blue second downward'}),
 11:(200,4,{0:'S7 fresh',1:'S7 12 h',2:'S7 24 h',3:'S7 5 day'}),
 12:(200,3,{0:'S8 12 min',1:'S8 9 min',2:'S8 3 min'}),
 13:(150,6,{0:'S9 dark upward',1:'S9 dark downward',2:'S9 middle upward',3:'S9 middle downward',4:'S9 light upward',5:'S9 light downward'})
}
def drawings(page):
    ticks=[]; traces=[]; line=[]
    for args,op in page.get_contents().operations:
        if op==b'm': line=[args]
        elif op==b'l': line.append(args)
        elif op==b'S' and line:
            if len(line)==2 and line[0][0]==line[1][0] and line[1][1]-line[0][1]==69:
                ticks.append(line[0][0])
            if len(line)>12:
                if traces and traces[-1][-1]==line[0]: traces[-1].extend(line[1:])
                else: traces.append(line)
            line=[]
    return sorted(set(ticks)),traces
d=PdfReader(pdf)
assert len(d.pages)==16
out=writer(sys.stdout,lineterminator='\n')
out.writerow(['pdf_page','curve','x_axis_0','x_axis_last_tick','last_tick_label','path_start_x','path_end_x','estimated_span_mAh_per_g'])
for pg,(label,n,ids) in axes.items():
    ticks,traces=drawings(d.pages[pg-1])
    assert len(traces)==n
    x,y=ticks[0],ticks[-1]
    assert all(abs(xx-(x+(y-x)*k/(len(ticks)-1)))<=1 for k,xx in enumerate(ticks))
    for idx,name in ids.items():
        points=traces[idx]
        start,end=points[0][0],points[-1][0]
        assert min(start,end)==x
        span=abs(start-end)*label/(y-x)
        out.writerow([pg,name,x,y,label,start,end,round(span,3)])
