from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('contact-identification','contact-identification','contact-diffusion','contact-provenance')):
    root=base/'manuscripts'/file
    text=(root/('bounds.md' if k==1 else 'README.md')).read_text()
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
        text=text.replace('The last example needs',r"""\includegraphics[width=\linewidth]{lag.pdf}

**Figure 1.** Weak minus enhanced phase lag for the two-frequency example. Dots mark the exact matches. Curves are predictions computed from the circuit parameters.

The last example needs""")
        text=text.replace('[Measurement scenarios]',r"""\includegraphics[width=\linewidth]{window.pdf}

**Figure 2.** Lower bounds on the measured high-to-low ratio of $J$, with the 5% amplitude allowance and independently bounded rates. Lines connect selected settings.

[Measurement scenarios]""")
    if k==2:
        text=text.replace('For amplitudes $a_i$',r"""\includegraphics[width=\linewidth]{diffusion.pdf}

**Figure 3.** Worst amplitude deviation as a percentage of each observed peak. Lines connect numerical fits at selected ratios. The dotted line marks the 5% allowance.

For amplitudes $a_i$""")
    text=re.sub(r'(?<![{0-9a-f])([0-9a-f]{64})(?![0-9a-f])',lambda m:r'\texttt{'+m[1]+r'}',text)
    text=re.sub(r'\\texttt\{([a-f0-9]{64})\}',lambda m:r'\newline{\small\texttt{'+m[1]+r'}}',text) if k!=3 else text
    if k==3:
        text=text.replace('~~~sh','~~~sh').replace('python3 -B projects/charging/scripts/contact_provenance.py', 'script=projects/charging/scripts/contact_provenance.py\npython3 -B "$script"')
    if k==0:
        text=text.replace("## Reproduce",r"""### Interpreting the measurement

A value below the threshold would leave several possibilities. The change could be smaller than twentyfold. The common-storage assumption could fail. The assumed amplitude error, electrical error or rate limits could also be too tight. A useful control is a repeat on an unchanged particle with the same phase reference.

## Reproduce""")
    if k==3:
        text=text.replace("## Replay",r"""## Sensitivity of the extracted time ratio

\includegraphics[width=\linewidth]{pixels.pdf}

**Figure 4.** The dotted line gives the direct workbook time ratio. Bars are the intervals under four digitization rules for each display. Both images describe the same comparison. The intervals quantify the effect of reading a graph. They do not describe variability between particles.

## Replay""")
        text=text.replace('| File | SHA-256 |\n|---|---|','**Source file digests**')
        text=re.sub(r'\| (S19 workbook|Supplement|Peer review) \| (\\texttt\{[a-f0-9]{64}\}) \|',lambda m:'\n'+m[1]+r'\quad {\small '+m[2]+'}\n',text)
    for h in (('## C73 ·','## C74 ·','## C76 ·'),('**Sharpness.**','## Certificate from'),('[Search results]','**Phase consequence.','For phase, when amplitude'),('## C79 ·','## C80 ·','## Sensitivity of the extracted'))[k]:
        text=text.replace(h,r'\newpage'+'\n\n'+h)
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
