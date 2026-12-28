from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('rest-forecast','rest-forecast','rest-diffusion')):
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
    if k: out.append(r'\clearpage')
    def figure(name,caption):
        return r'\includegraphics[width=\linewidth]{'+name+'}\n\n'+caption+'\n\n'
    if k==0:
        text=text.replace('## C98',r'\newpage'+'\n\n## C98')
        text=text.replace('All errors are in mV.',figure('learned','**Figure 1.** Each test cell is excluded from both lag and coefficient selection. Repeated pauses come from the same physical cells.')+'All errors are in mV.')
        text=text.replace('## Sampling',r'\newpage'+'\n\n## Sampling')
    elif k==1:
        for marker in ('## C95','## Optimal','## C96','## Checking'):
            text=text.replace(marker,r'\newpage'+'\n\n'+marker)
        text=text.replace('Now allow **all**',figure('cutoff','**Figure 2.** The signed two-mode history in the example below fits between 0 and 1 mV up to the threshold. The same history cannot stay hidden at an earlier time.')+'Now allow **all**')
        text=text.replace('The upper bound for the full',figure('hidden','**Figure 3.** The lower-bound examples can both be recorded as zero from 2 to 4 s with half a millivolt of error per reading. They diverge by almost 12 mV at the target.')+'The upper bound for the full')
    else:
        text=text.replace('## Where',r'\newpage'+'\n\n## Where')
        text=text.replace('Against log time',figure('temps','**Figure 4.** Error using the ten-second curve minus error using log time, 4 s predicting 5 s. Small differences can depend on clock and meter error.')+'Against log time')
        text=text.replace('## C100',r'\newpage'+'\n\n## C100')
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
