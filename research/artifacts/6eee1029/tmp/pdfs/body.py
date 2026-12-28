from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('uptake-amplitude','uptake-horizon','uptake-delay')):
    root=base/'manuscripts'/file
    text=(root/'README.md').read_text()
    def link(m):
        url=m[1]
        return '](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/'+str((root/url).resolve().relative_to(base))+('/README.md' if url.endswith('/') else '')+')'
    text=re.sub(r'\]\((\.\.[^)]+)\)',link,text)
    text=text.replace('–','-').replace('—','-').replace('−','-')
    if k:
        out.append(r'\clearpage')
    out.append(text.replace('## 2. Exact identifiability',r'\newpage'+'\n\n## 2. Exact identifiability'))
Path('body.md').write_text('\n\n'.join(out))
