from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('pulse-history','pulse-history')):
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
    if k:
        out.append(r'\clearpage')
        text=text.replace('## Comparing two measured currents',r"""\includegraphics[width=\linewidth]{memory.pdf}

**Figure 3.** Maximizing over all decay rates gives a 9.08 mV allowance after 4 s and about 0.0123 mV after 3000 s. Current during the rest is accounted for separately.

\newpage

## Comparing two measured currents""")
        text=text.replace('## C93 ·',r'\newpage'+'\n\n## C93 ·')
        text=text.replace('## Returning to measured data',r"""\newpage

## Returning to measured data

\includegraphics[width=\linewidth]{peaks.pdf}

**Figure 4.** Signed residual for a 1 V starting mode with a 4 s rest, 100 ms pulse and 250 ms earlier reading. Reversing the initial sign reverses the error.""")
        text+=r"""

### Independent arithmetic check

For this example set $x=\exp(-k/20)$. The residual is $(1+c)x^{80}-x^{82}-c x^{75}$. With $c=0.3770861046006758$ its derivative after dividing by $x^{74}$ has at most two positive roots by Descartes' rule. Both can be isolated by rational bisection. Bounding both peaks from above and using the two signed amplitudes on page 7 for a lower bound gives

$
0.2750250108 < \text{optimal worst error in mV} < 0.2750250109 .
$

The review bundle includes the standalone Python check. These digits quantify the mathematical example only."""
    else:
        for h in ('## Coverage','## C94','## Extraction'):
            text=text.replace(h,r'\newpage'+'\n\n'+h)
        text=text.replace('At 10 and 20 °C,',r"""\includegraphics[width=\linewidth]{paired.pdf}

**Figure 1.** Signed margins with a 5 V history budget and 5 mA per current sample. Each line joins the same cell and charge label. Above 5 mV the model fails even allowing 5 mV per dip.

At 10 and 20 °C,""")
        text=text.replace('With the minimax correction',r"""\includegraphics[width=\linewidth]{short.pdf}

**Figure 2.** Counts out of 44, using the same baseline 250 ms earlier. The uncorrected result was zero at all three settings.

With the minimax correction""")
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
