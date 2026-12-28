from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('facet-kinetics','size-response','sodium-inventory','channel-design')):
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
    text=re.sub(r'\x60([a-f0-9]{64})\x60',lambda m:r'\newline\texttt{'+m[1]+r'}\newline{}',text)
    text=text.replace("curl -fL https://pmc-oa-opendata.s3.amazonaws.com/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li_source.xlsx","host=https://pmc-oa-opendata.s3.amazonaws.com\ncurl -fL $host/PMC12635391.1/41467_2025_65068_MOESM5_ESM.xlsx -o /tmp/li_source.xlsx")
    text=text.replace('LI_FACET_WORKBOOK=/tmp/li_source.xlsx python3','export LI_FACET_WORKBOOK=/tmp/li_source.xlsx\npython3')
    if k:out.append(r'\clearpage')
    for title in ('## 3. C59.', '## Decision and limits','## 4. Constructive'):
        text=text.replace(title,r'\newpage'+'\n\n'+title)
    if k==1:
        text=text.replace("## 4. Decision",r"""
### A response attaining the minimum

\includegraphics[width=\linewidth]{variation.pdf}

**Figure 1.** The four plateaus form a single hypothetical response. Within each shaded or unshaded channel, the letters mark the assigned locations for A and B. In channel 54 the A point lies on the lower plateau and the B point on the upper one. The two arms reverse their order in the adjacent channels. All locations are schematic. No such segregation was measured.

## 4. Decision""")
    if k==2:
        text=text.replace("## Reproduction and source rights",r"""
### Sensitivity across the 97 discharges

\includegraphics[width=0.83\linewidth]{sodium.pdf}

**Figure 2.** Each segment spans the smallest and largest lower bounds over a group of cycles. These are ranges across discharges, not confidence intervals. The calculation uses the direct charge endpoint scenario after cycle 6, the stressed efficiency reconstruction for earlier cycles and a 20 mV allowance in the profile matching. Every value remains above zero under the joint assumptions.

## Reproduction and source rights""".replace('These are ranges across discharges, not confidence intervals.', 'The ranges describe the observed discharges.'))
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
