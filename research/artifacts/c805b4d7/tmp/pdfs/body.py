from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('optical-controls','optical-controls','optical-relaxation','optical-depth')):
    root=base/'manuscripts'/file
    text=(root/('phase.md' if k==0 else 'README.md')).read_text()
    def link(m):
        url=m[1]
        if '://' in url:return m[0]
        u,sep,frag=url.partition('#')
        href=str((root/u).resolve().relative_to(base))+('/README.md' if u.endswith('/') else '')
        return '](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/'+href+sep+frag+')'
    text=re.sub(r'\]\(([^)]+)\)',link,text)
    text=text.replace('–','-').replace('—','-').replace('−','-')
    text=re.sub(r'curl -fL (https://pmc-oa-opendata.s3.amazonaws.com)/(PMC.*)',lambda m:'host='+m[1]+'\ncurl -fL $host/'+m[2],text)
    text=text.replace('NIU_WORKBOOK=/tmp/niu.xls python3','export NIU_WORKBOOK=/tmp/niu.xls\npython3')
    text=re.sub(r'\x60([a-f0-9]{64})\x60',lambda m:r'\texttt{'+m[1]+r'}',text)
    text=re.sub(r'\*\*([a-f0-9]{64})\*\*',lambda m:r'\texttt{'+m[1]+r'}',text)
    if k:out.append(r'\clearpage')
    if k==0:
        text=text.replace('### Loss and scope',r"""
\includegraphics[width=\linewidth]{lag.pdf}

**Figure 1.** Limits on the weak minus enhanced phase lag at 5% of peak. The orange line lies above the green line at settings with certified separation. Lines connect sampled settings for readability. Overlap makes the test inconclusive.

### Loss and scope""")
    if k==2:
        text=text.replace('**Noise metric.**',r"""
\includegraphics[width=\linewidth]{spectra.pdf}

**Figure 2.** Coincident markers mean no improvement is possible, even over arbitrary distributions of positive relaxation times. All seven panels come from the same publication.

**Noise metric.**""")
    if k==3:
        text=text.replace('## C68 ·',r"""
\includegraphics[width=\linewidth]{depth.pdf}

**Figure 3.** The thin lines span all 29 inferred depths under the origin fit to Figure 20g. The vertical line marks two unit cells. Labels show medians.

## C68 ·""")
    text=re.sub(r'(?<![{0-9a-f])([0-9a-f]{64})(?![0-9a-f])',lambda m:r'\texttt{'+m[1]+r'}',text)
    text=re.sub(r'\\texttt\{([0-9a-f]{64})\}',lambda m:r'\newline{\small\texttt{'+m[1]+r'}}',text)
    for title in ('| Absolute allowance per peak','## Verification and limits','## What the amplitude data say','## C66 ·','## Prior work and decision','### Two additional sensitivity tests after scoring'):
        text=text.replace(title,r'\newpage'+'\n\n'+title)
    text=text.replace('## C68 ·',r'\newpage'+'\n\n## C68 ·')
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
