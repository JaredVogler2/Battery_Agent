# A four-site contrast to check after relaxation

28 December 2026. Exploratory after inspecting all fixed-coordinate energies, spatial symmetries and the selected local relaxations in `../opt`. The complete relaxation scan was still running. I had not read relaxed energies for the following quartet test.

For system $X$ with two neutral Li removals write

$$
 R_X(a,b,c,d)=E_X(a,d)+E_X(b,c)-E_X(a,c)-E_X(b,d).
$$

Use original site numbers $A=(17,19,28,33)$, all near the substituted site. Translate **all four simultaneously** by primitive $(1,0,1)$ to $B=(22,24,31,43)$, all outside the first shell. Test

$$
 D=[R_W(A)-R_W(B)]-[R_{host}(A)-R_{host}(B)].
$$

For a host with intact translation symmetry the second difference vanishes. Keep it to check numerical conditioning and possible different electronic or structural states. Inspect the same site labels and coordinates before assigning the result to the original motif. Each $R$ eliminates every individual-site energy. The difference between translations also eliminates any position-independent change in the vacancy-pair interaction for a given displacement and pair of crystallographic sites.

The site combination was identified while examining the largest fixed departure from additivity among first-shell quartets. I inspected the eight translations before choosing B, which maximizes the smallest site-to-W distance. This is an in-sample discovery comparison. Freeze the following test for the local relaxations. Does $D>0$ survive in **both** related weight sets? Report both signs and all contributing energies, even for a reversal. A numerical sign unsupported by tolerances, a different vacancy identity or an unmatched state is inconclusive. Repeat representative configurations with stricter optimization before a physical interpretation. The contrast would detect environment dependence beyond the stated null. It cannot distinguish local dielectric, elastic, electronic or model effects. No electrochemical prediction is implied.

## Secondary test before examining any relaxed quartet scores

After inspecting the eight **fixed** results and fitting a position-dependent screening counterexample to D, I selected another comparison. Use the same quartet translated by (0,1,0) minus that translated by (0,0,1). For each of the eight pairs exactly one site is in the W first shell. Each translation keeps the pair displacement vectors, and the near role moves from sites a,b in the transition-metal layer to c,d between layers. Call this shift difference J. Test whether **J is positive** in both relaxed tables, separately from D. This is exploratory. The additional control removes any translation-independent change in pair energy conditioned on the **count** of near vacancies, including a change that depends on ordered crystallographic site types and direction. A model may still distinguish which of those sites is near.
