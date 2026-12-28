from pathlib import Path
import re
base=Path('../../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
root=base/'manuscripts'/'sodium-rates'
text=(root/'README.md').read_text()
def link(m):
    url=m[1]
    if url.startswith(('https','sodium-gaps','#')):return m[0]
    actual,_,anchor=url.partition('#')
    return '](https://github.com/JaredVogler2/Battery_Agent/blob/'+sha+'/'+str((root/actual).resolve().relative_to(base))+('/README.md' if actual.endswith('/') else '')+('#'+anchor if anchor else '')+')'
text=re.sub(r'\]\(([^)]+)\)',link,text)
text=text.replace('–','-').replace('—','-').replace('−','-').replace('sodium-gaps.svg)', 'gaps.pdf){width=99%}').replace('](#source-and-reuse)','](https://doi.org/10.14459/2026mp1840745)')
text=text.replace('## 1. Data',r'\clearpage'+'\n\n## 1. Data')
Path('body.md').write_text(text.replace("MJBRe021 supplies", r"\newpage"+"\n\nMJBRe021 supplies"))
