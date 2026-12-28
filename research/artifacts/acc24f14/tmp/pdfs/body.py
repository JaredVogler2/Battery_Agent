from pathlib import Path
import re
base=Path('../../check').resolve()
sha=(base.parent/'revision.txt').read_text().strip()
out=[]
for k,file in enumerate(('rest-forecast','rest-forecast','rest-diffusion','rest-forecast','rest-forecast')):
    root=base/'manuscripts'/file
    text=(root/('bounds.md' if k==1 else ('four.md' if k==3 else 'rounded.md' if k==4 else 'README.md'))).read_text()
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
        text=text.replace('To check case 2,',figure('regimes','**Fixed-lag example.** With increasing uncertainty, first the balanced coefficient persists, then the coefficient falls and holding becomes optimal.')+'To check case 2,')
        text+="""

## Comparison with earlier extrapolation results

[Brown and Grabovsky, equations 2.1 to 2.4 and Theorem 2.1](https://arxiv.org/abs/2401.15178v2), use differences of completely monotone functions. Their error is relative to the sum of the two curve norms, with squared differences integrated over an interval. Their local problem in section 7 fixes a reference curve. The support discussed in Theorem 7.1 is the support of a measure over decay rates.

Here the number of **voltage observation times** is constrained. The norm bound applies to the total absolute amplitude of the initial modes. The error limit holds separately at each observation time. The offset is arbitrary. Differences of positive measures can also be signed, so the sign of a mode alone is an insufficient distinction. The three versus four reading result on pages 12 to 14 needs a separate review against prior optimal sampling theory.
"""
        text=text.replace('## C95 ·',"""## Related questions

[Brown and Grabovsky](https://scispace.com/papers/on-feasibility-of-extrapolation-of-completely-monotone-49ows6162r) study how far completely monotone functions can separate outside an interval of relative agreement. [Belforte, Bona and Frediani](https://scispace.com/papers/optimal-sampling-schedule-with-unknown-but-bounded-2qlb6i447w) and [Micchelli](https://scispace.com/papers/optimal-sampling-design-for-parameter-estimation-and-p-2dxvadga8i) study sampling under bounded errors. Here we ask how many readings, including the present, suffice when relaxation modes have either sign and the voltage offset is unknown. Priority remains open.

\\newpage

## C95 ·""")
        text=text.replace(r'\newpage'+'\n\n## Related questions','## Related questions')
    elif k==3:
        text=text.replace('Through 2.06894933',figure('lag','**Figure 5.** Dots are measurement times. Diamonds are forecast targets. Errors summarize the best guarantee at each history length. The displayed times are rounded.')+'Through 2.06894933')
        text=text.replace('## Why',r'\newpage'+'\n\n## Why')
        text=text.replace('For each row write',figure('coverage','**Figure 6.** Each colored region has its own pair of hidden histories. Numbers refer to table rows. The triangle covers every pair of permitted lags.')+'For each row write')
        text=text.replace('## Four observations',r'\newpage'+'\n\n## Four observations')
        text=text.replace('To generate candidates,',figure('extra','**Figure 7.** Both witnesses use three signed modes. At 2.3 seconds the earlier witness has left that band.')+'To generate candidates,')
    elif k==4:
        text=re.sub('We returned to.*?## Compare the same recorded targets', 'On these same four cells, the pair trained on other batteries still gave the smallest mean errors.',text,flags=re.S)
        text=text.replace('## What changed','')
        text=text.replace('**Inside**',figure('rounded','**Figure 8.** Each pair of bars uses the same test pauses. The weights and times change between rules. HAKADI 2 is a single sodium-ion cell.')+'**Inside**')
    else:
        text=text.replace('## Where',r'\newpage'+'\n\n## Where')
        text=text.replace('Against log time',figure('temps','**Figure 4.** Error using the ten-second curve minus error using log time, 4 s predicting 5 s. Small differences can depend on clock and meter error.')+'Against log time')
        text=text.replace('## C100',r"""## Which observation would distinguish the curves?

The HAKADI product illustrates why one second can be too short to distinguish explanations. At the main timing, the two product averages differ by about one microvolt in absolute error. At 2 s predicting 7 s the difference is about 89 microvolts. These values are differences in prediction scores and do not measure instrument accuracy.

A stronger test would hold out entire cell lots, randomize pulse duration within comparable starting conditions and record an independent voltage reference with a shared clock. Fix coefficients and time windows before observing the test voltages. Compare signed and absolute errors per cell at each temperature. A systematic sign change across temperatures would challenge a fixed shape even when mean absolute errors look similar.

\newpage

## C100""")
    out.append(text)
Path('body.md').write_text('\n\n'.join(out))
