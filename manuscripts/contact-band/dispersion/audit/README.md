# Independent arithmetic check of C109

[Study](../) · [Verifier](sturm.py) · [Physical examples and adversarial tests](checks.py)

**All 312 angle boxes passed.** I checked the resistance and dispersion directions, the normalization of the blocking atom, and the whole positive rate axis independently. I also compared all 32 peak-normalized amplitudes against the original workbook. No optimizer, proof-module import or numerical root tolerance enters the verdict. The same JSON trees provide the proposed multipliers in both verifications.

Here $d$ bounds the **true** ratio $J(10)/J(0.001)$, $P=J(\infty)$ with the blocking coefficient set to one, and $p=P/J(0.001)$. The upper column gives an attainable value rounded upward from [the example circuits](../examples.csv). The bounds assume independent optical gains, the same passive spectrum in both arms, a resistance ratio of at least 20 and an allowance of 0.05 of each measured peak.

| File stem | $d$ | Necessary | Example upper | Boxes | Max depth |
|---|---:|---:|---:|---:|---:|
| four_normalized | 4 | $p>1519$ | 1519.440266 | 49 | 28 |
| four_absolute | 4 | $P>1519.46$ | 1519.469438 | 60 | 35 |
| four_precise | 4 | $P>1519.469$ | 1519.469438 | 68 | 43 |
| meter_absolute | 204/49 | $P>1402.57$ | 1402.570667 | 64 | 44 |
| five_absolute | 5 | $P>1005.19$ | 1005.200363 | 71 | 36 |

A measured ratio at most 4 with independent relative errors at most 2% implies the fourth row since $4(1.02/0.98)=204/49$. At exact $d=4$, the absolute bound and witness differ by less than 0.000438. That is a bound on mathematical optimization error for the specified inputs. The smallest amplitude slack of each displayed witness is about $1.7\times 10^{-10}$ of the peak, at 0.08 Hz in the enhanced arm. Changing the error model or rounding witness parameters can change feasibility. The experiment has no such demonstrated precision.

## Logic checked

The real and imaginary parts of $F=ifZ$ lie in the first quadrant. Its unit direction is $n(u)=(1-u^2,2u)/(1+u^2)$ with $0\le u\le1$. In an angle box $[a,b]$, the two signed determinants with its endpoint directions must be nonnegative in the correct order. Solve $s\cdot n(a)=s\cdot n(b)=1$ directly. Then

$$
 s\cdot n(u)-1=\frac{2(u-a)(b-u)}{(1+u^2)(1+ab)}\ge0 .
$$

At 0.02 Hz in the same arm, any unit projection is a lower bound on the modulus. The unknown gain must exceed or equal the reference lower amplitude times that modulus and must be at most the test upper amplitude times the tested modulus. This fixes the direction of the linear relaxation. The proof uses enhanced readings at 0.08, 0.2 and 0.8 Hz and the weak reading at 0.01 Hz, each relative to the same arm's 0.02 Hz. The examples must additionally pass every unused reading.

For each weighted sum, evaluate its action on the two pure series-resistance directions $(1,20),(0,1)$ and require nonpositivity. Require strict negativity at the unit blocking atom. In the absolute version the cap contributes at that atom alone, while the subtracted mass includes **every** atom, including the blocker. The normalized cap multiplies the 0.001 Hz response of each mass. Infinite total mass trivially exceeds the bounds if impedance stays finite, so integrating this separation requires only finite mass.

For an ordinary unit mode at rate $t$, multiply the resulting scalar by the seven positive factors $t^2+f^2$. This is a polynomial of degree at most 14. Recover it up to positive scale by Newton forward differences at 15 exact integer nodes. Check a further rational evaluation at $1/137$. Count distinct positive roots by the difference in Sturm sign variations at zero and positive infinity using integer negative remainders. Each polynomial had degree 14, negative endpoint signs and zero positive roots. The angle tree covers the four-dimensional cube by recursive bisection. No frequency mesh is assumed to capture extrema.

The witness calculation expands $|Z|^2$ into pairwise products and compares squared optical amplitudes exactly. The tests include a perturbed witness, false certificates, a double root, and two roots so close that all interpolation nodes have the same sign. These controls check why a grid alone would be inadequate.

## Replay

Run in this directory. Python 3.10+ and its standard library suffice offline.

~~~sh
python3 -B sturm.py
python3 -B checks.py -v
~~~

The optional source replay also needs xlrd. The [Niu et al. workbook](https://pmc-oa-opendata.s3.amazonaws.com/PMC9051208.1/41467_2022_30058_MOESM3_ESM.xls) is associated with [Nature Communications 13, 2316](https://doi.org/10.1038/s41467-022-30058-4). The verifier checks SHA-256 and reads Supplementary Figure19, columns C–D and F–G, comparing each arm to the [existing normalized table](../../../../projects/charging/results/contact_band_amplitudes.csv).

~~~sh
python3 -B sturm.py --workbook /path/to/niu.xls
~~~
