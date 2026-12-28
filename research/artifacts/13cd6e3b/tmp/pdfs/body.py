from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('rate-scaling','particle-kinetics','sodium-polarization')):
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
    text=re.sub(r'curl -fL (https://pmc-oa-opendata.s3.amazonaws.com)/(PMC.*)',lambda m:'host='+m[1]+'\ncurl -fL $host/'+m[2],text)
    text=text.replace('PB_TABLE_S1=/tmp/pbsi.pdf python3','export PB_TABLE_S1=/tmp/pbsi.pdf\npython3')
    text=text.replace('LI_FACET_WORKBOOK=/tmp/li.xlsx python3','export LI_FACET_WORKBOOK=/tmp/li.xlsx\npython3')
    text=text.replace('Ω',r'$\Omega$')
    text=text.replace('## C62 ·',r'\newpage'+'\n\n## C62 ·')
    text=text.replace('Anywhere inside channels','Inside channels')
    text=text.replace('Best possible with any positive factor','Best shifted fit')
    text=text.replace('**Decision.** A constant resistance',r'\newpage'+'\n\n**Decision.** A constant resistance')
    text=text.replace('A constant resistance difference','A constant resistance difference')
    if k==0:
        text=text.replace("## Relation to prior work",r"""
\includegraphics[width=\linewidth]{scale.pdf}

**Figure 1.** Minimum guaranteed mismatch for at least one of the twelve means under three mass allowances, with uncertainty in shares and diameter locations. These are lower bounds on model error. The independent shift in C60 changes a different quantity.

## Relation to prior work""")
    if k==1:
        text=text.replace("## Decision and replay",r"""
\includegraphics[width=0.79\linewidth]{impedance.pdf}

**Figure 2.** Removing two particles can bring the broader family below a factor of two. Each bar shows the best subset for that particular test. The two families need not select the same subset.

## Decision and replay""")
    if k==2:
        text=text.replace("## Reproduction and credit",r"""
\includegraphics[width=\linewidth]{losses.pdf}

**Figure 3.** Each bar counts incompatible cycles among the same 97 discharges at a 20 mV allowance. A comparison left unresolved by a bound may still be physically impossible.

## Reproduction and credit""")
    text=text.replace(r'\newline{}.',r'.\newline{}').replace(r'\newline{}'.replace('{}','{}')+' to',r' to')
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
