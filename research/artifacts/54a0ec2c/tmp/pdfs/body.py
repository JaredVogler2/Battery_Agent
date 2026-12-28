from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('uptake-onset','output-match','sodium-throughput')):
    root=base/'manuscripts'/file
    text=(root/'README.md').read_text()
    def link(m):
        url=m[1]
        return '](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/'+str((root/url).resolve().relative_to(base))+('/README.md' if url.endswith('/') else '')+')'
    text=re.sub(r'\]\((\.\.[^)]+)\)',link,text)
    text=text.replace('–','-').replace('—','-').replace('−','-')
    text=text.replace("curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC13178537.1/sciadv.aed4045_data_s1.zip -o /tmp/wu-data-s1.zip","host=https://pmc-oa-opendata.s3.amazonaws.com\ncurl -fL $host/PMC13178537.1/sciadv.aed4045_data_s1.zip -o /tmp/wu-data-s1.zip")
    for title in ('### Can output and duration both match?', '## M07 · Can one fixed additive mass explain all five energy pairs?', '| Host | Cumulative gain counting NFO'):
        if title in text and not title.startswith('## M07'):
            text=text.replace(title,r'\newpage'+'\n\n'+title)
    if k:
        out.append(r'\clearpage')
    out.append(text.replace('](#6-verification-and-limits)','](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/manuscripts/uptake-onset/README.md#6-verification-and-limits)'))
Path('body.md').write_text('\n\n'.join(out))
