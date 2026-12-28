from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('uptake-ramp','sodium-profiles','storage-inventory')):
    root=base/'manuscripts'/file
    text=(root/'README.md').read_text()
    def link(m):
        url=m[1]
        if '://' in url:return m[0]
        u,sep,frag=url.partition('#')
        href=str((root/u).resolve().relative_to(base))+('/README.md' if u.endswith('/') else '')
        return '](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/'+href+sep+frag+')'
    text=re.sub(r'\]\(([^)]+)\)',link,text)
    text=text.replace('–','-').replace('—','-').replace('−','-')
    text=text.replace("curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx","host=https://pmc-oa-opendata.s3.amazonaws.com\ncurl -fL $host/PMC12748663.1/41467_2025_66492_MOESM8_ESM.xlsx -o /tmp/qin.xlsx")
    text=re.sub(r'\x60([a-f0-9]{64})\x60',lambda m:r'{\footnotesize\texttt{'+m[1]+'}}',text)
    for title in ('## 2. C50.', '## 4. C51', '## S11', '### Measured contrasts'):
        text=text.replace(title,r'\newpage'+'\n\n'+title)
    if k:out.append(r'\clearpage')
    if k==0:
        text+=r"""

### Five contacts in the synthetic example

\includegraphics[width=\linewidth]{contacts.pdf}

**Figure 1.** The orange dots mark five readings at which the two-time model and its fitted single-time rival differ by approximately 1.0006% of the step, with alternating signs. The shaded band extends to ±1%, twice the allowed 0.5% error under each explanation. The dots clear its edges by less than the thickness of the line. The interval bounds in section 4 establish the strict comparison.

The clock axis expands early times. The plotted fit uses $h=s=.001$, $w=.00001$, $b\approx.000225$. Values on the horizontal axis are rounded. The exact trial parameters are in the [certificate file](../../projects/charging/scripts/ramp_trials.json).
""".replace('../../projects/charging/scripts/ramp_trials.json','https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/projects/charging/scripts/ramp_trials.json')
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
