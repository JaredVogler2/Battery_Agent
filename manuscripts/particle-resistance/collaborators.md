# Who could test the particle-resistance result?

[Paper](article.pdf) · [Proofs and experiment](supplement.pdf) · [Study files](./) · [Two circuits](../contact-identification/) · [Electrical bound](../contact-band/dispersion/) · [Source audit](../contact-provenance/)

**Start with Lior Sepunaru for the measurement and Yury Grabovsky for the proof.** Ask Wei Wang separately about how the original curves were normalized. These are complementary questions, so a reply to one need not delay the others.

The list reflects research fit. This search involved no outreach. No agreement, review or endorsement is implied. Public professional contact routes were checked on 31 December 2026. Confirm the current listing before writing. Contact one person at a time for each role and tailor the question to their work.

## First conversations

### Lior Sepunaru · University of California, Santa Barbara

**[Department profile and email](https://www.chem.ucsb.edu/people/lior-sepunaru)** · [Roehrich and Sepunaru, 2024](https://doi.org/10.1021/acsmeasuresciau.4c00017)

They measured impedance on individual Prussian blue particles and described the difficulty of separating contact resistance from charge transfer. Their 1 Hz to 1 kHz experiment used sodium. The optical comparison used potassium. Their measurements cannot substitute for a paired test on the original particle.

**Proposed collaboration.** Design a stability and background test for a new particle. Can two successive sweeps on an unchanged particle distinguish a change in the imaginary impedance from drift? The new bound uses 0.05 and 10 Hz, shortening the slow cycle to 20 seconds from the 1,000 seconds required at 0.001 Hz. Ask whether phase calibration, drift and background can be controlled at these endpoints before repeating across contact states. Report failed contacts and the reason for each exclusion.

### Yury Grabovsky · Temple University

**[Department profile and email](https://cst.temple.edu/directory/yury-grabovsky)** · [Published contact footnote, p. 1](https://arxiv.org/pdf/2405.20108) · [Stieltjes reconstruction and uncertainty, 2022](https://doi.org/10.1137/21M1392279)

His reconstruction method addresses uncertainty in passive impedance from complex observations. This project starts from optical magnitudes in two states with unknown gains and a shared distribution of relaxation rates. That distinction needs a critical check against prior results.

**Proposed collaboration.** Independently derive or challenge the lower bound on capacitance dispersion. Could a known interpolation theorem already imply the result? In particular, test the passage from magnitude intervals to inequalities over every nonnegative spectrum, including very fast and very slow modes. Send the [certificate derivation](../contact-band/dispersion/#proof) and the [separate arithmetic check](../contact-band/dispersion/audit/).

### Wei Wang · Nanjing University · Original study correspondence

**[Current correspondence link](https://www.nature.com/articles/s41467-026-70625-7#corresp-c2)** · [Original Niu et al. study, 2022](https://doi.org/10.1038/s41467-022-30058-4) · [Zhang et al., 2026](https://doi.org/10.1021/acs.analchem.5c06329)

Use the correspondence link in the 2026 *Nature Communications* article. The [ORCID](https://orcid.org/0000-0002-4628-1755) matches the original corresponding author, and the institutional email domain printed there differs from the 2022 record. The later impedance microscopy paper demonstrates high-frequency measurements on light-emitting diodes. Its bandwidth alone cannot establish the fast response of a battery particle.

**First ask.** Could the team share the two normalization factors, any phase records and the capacitance assumptions behind Supplementary Figure 19? Ask if Ben Niu would be the appropriate person for a joint reanalysis. Record which constraints were actually available to the original investigators. The optical ambiguity leaves their reported interpretation possible. A factual clarification merits credit. A joint reanalysis could warrant a discussion about authorship. Involve an independent group for replication.

## Additional options by question

| Question for a potential collaborator | Verified professional contact and research fit | Specific contribution to propose |
|---|---|---|
| Which physical capacitance can be bounded from a finite band? | [Timo Danner, German Aerospace Center, Stuttgart, correspondence on p. 17546](https://elib.dlr.de/230957/1/d6cp00720a.pdf) · [Lower bounds for constant-phase-like elements under uncertainty](https://doi.org/10.1039/D6CP00720A) | Compare a lower bound on a component capacitance with the ratio of two limiting effective series capacitances used here. Identify whether a separate experimental upper bound on this ratio can be justified. |
| How much do the assumed errors matter? | [Francesco Ciucci, University of Bayreuth](https://www.fc.uni-bayreuth.de/en/) · [Bayesian analysis of distributions of relaxation times](https://doi.org/10.1016/j.electacta.2015.03.123) | Compare the deterministic bounds with an uncertainty analysis using replicate-derived errors. Separate information in the readings from assumptions about the smoothness of the spectrum. |
| Does the optical signal track charge after drying? | [Clare P. Grey, University of Cambridge](https://www.ch.cam.ac.uk/person/cpg27) · [Operando optical tracking of individual battery particles](https://doi.org/10.1038/s41586-021-03584-2) | Design an unchanged-particle control and a charge calibration in both conditions. Test whether one constant gain per condition is adequate. |
| Could particle geometry or diffusion change the inference? | [Martin Z. Bazant, MIT](https://cheme.mit.edu/profile/martin-z-bazant/) · [Diffusion impedance and nanoparticle geometry](https://doi.org/10.1149/2.023301jes) | Compare the [finite diffusion cases](../contact-diffusion/) against the shared passive model. Check where a finite limiting capacitance ratio ceases to be physically meaningful. |

## Short first messages

Replace the signature and include a sentence describing your own contribution. Link the study, then offer the longer technical files if helpful. Choose a role based on the work the person could lead. Agree on contributions, data permissions, AI disclosure, writing and accountability before settling the author list.

### To Lior Sepunaru

**Subject — Could single-particle impedance distinguish two explanations of the same optical data?**

Dear Professor Sepunaru,

Your paper with Brian Roehrich describes contact instability in measurements of individual Prussian blue particles. I am preparing a methods paper on a related question. The analysis, code and draft used substantial AI assistance. In a reanalysis of Niu et al.'s data, circuits with fivefold and twentyfold changes in series resistance both fit 32 optical amplitudes within an assumed 5% of peak. Both predict identical optical phase and amplitude at 0.2 and 0.4 Hz.

Would you be open to a short discussion of a paired measurement on the same particle? A new bound uses 0.05 and 10 Hz, with 20 seconds per cycle at the slow end. Could a single contact stay stable for enough cycles to measure the reactive signal above background? I would welcome a collaborator to design the controls and choose a realistic measurement band.

[Study and reproducible calculations](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/particle-resistance)

Best regards,

[Your name]

### To Yury Grabovsky

**Subject — Do paired optical magnitudes bound passive impedance dispersion?**

Dear Professor Grabovsky,

Your work on reconstructing Stieltjes functions from approximate observations is central to a question I am investigating. We have two sets of optical magnitudes with separate gains and a common passive storage response. Under a proposed resistance ratio, the data impose a lower bound on the ratio of limiting effective series capacitances. The proof uses interval bounds on unknown directions and a sign test over the continuous rate axis. I used substantial AI assistance to develop the mathematics, code and draft.

Would you be interested in checking whether existing interpolation results imply this bound or whether an independent derivation could sharpen it? I am looking for a mathematical collaborator to help establish exactly what follows from these data.

[Derivation and certificates](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/particle-resistance)

Best regards,

[Your name]

### To Wei Wang

**Subject — Question about normalization in Niu et al., Supplementary Figure 19**

Dear Professor Wang,

I am preparing a methods study using the public amplitudes for the Prussian blue particle before and after drying in Supplementary Figure 19 of your 2022 *Nature Communications* paper. The analysis, code and draft used substantial AI assistance. I would like to distinguish the information retained by the normalized curves from any additional calibration used to estimate particle resistance.

Could you point me to the normalization factors and the capacitance assumptions behind the comparison? If a phase record or original fit is available for this particle, I would be grateful to learn how to access and cite it. Would Ben Niu or another member of the team be the right person to discuss a reanalysis with?

[The source comparison](https://github.com/JaredVogler2/Battery_Agent/tree/main/manuscripts/contact-provenance)

Best regards,

[Your name]
