from pathlib import Path
import re
p=Path("body.tex")
s=p.read_text()
i=s.rindex(r'\begin{longtable}',0,s.index('C41 pair plus'))
j=s.index(r'\end{longtable}',i)+len(r'\end{longtable}')
widths=iter(['0.155','0.108','0.142','0.142','0.208','0.245'])
table=re.sub(r'\\real\{[0-9.]+\}',lambda m:r'\real{'+next(widths)+'}',s[i:j])
table=table.replace('Reference times','Times').replace('Finite witness interior times','Interior times')
p.write_text(s[:i]+r'\begingroup\small '+table+r'\endgroup'+s[j:])
