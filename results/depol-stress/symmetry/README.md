# Symmetry obstruction under depolarizing noise

An equitable partition of the syndrome-labeled Tanner graph gives a sufficient condition for symmetry-preserving flooding to miss a reachable syndrome at every sweep. The partition begins with equal colors on all sites and with the observed syndrome bit as the initial color of each check. Refinement splits vertices by their old color and the multiset of pairs `(edge Pauli, opposite vertex color)`. Binary refinement uses one edge type and runs separately on each CSS matrix.

## Why the certificate works

At initialization, homogeneous depolarizing priors give equal messages on corresponding colored edges. Inductively, a check-to-variable update sees the recipient edge type, the check's syndrome bit, and the same multiset of other input messages on every edge of a given type. For a variable-to-check update, the recipient is removed from an equal multiset of check messages and the prior is the same. The BP4 commutation projections are functions of the message and the edge Pauli. Thus both messages and site beliefs preserve their color equalities. This argument includes sum-product, min-sum, normalized min-sum, and homogeneous damping or clipping because each update respects the same equality. It applies to exact arithmetic or to implementations that preserve those equalities.

Any shared deterministic readout, including a fixed global order for tied Pauli symbols, assigns one symbol to all sites of a color. The certificate permits a free value per color, so it also rules out any readout that resolves ties once per color. In BP4, a color's Pauli has independent binary X and Z components. For an X-check row, sum its entries over each site color modulo two and multiply by the color's Z component. Do the same for each Z check using the X components. These quotient systems together represent every possible color-constant Pauli word. For the binary decoder, use a separate site partition per sector and form each quotient with that partition. Both sectors can use independent policies and iteration counts. A complete binary result is impossible if either sector's quotient is inconsistent.

An inconsistency witness is a list of check rows whose sum in the quotient is zero while their observed syndrome bits sum to one. For example, the 4D toric strip has a violated X check at row 1 with an even number of incident sites in every color, so this single row provides the witness. An infeasible BP4 quotient together with an infeasible binary quotient certifies the full portfolio. A feasible quotient establishes only that some color-constant word has the syndrome. Decoder dynamics still determine which words are reached. Per-site perturbations, individualized ties, and check-graph changes can break the color equalities.

## Full-prior physical witnesses

The panel uses the repository's CSS code matrices without pinning or restricting any site. Each specified physical error has probability `(p/3)^w (1-p)^(n-w)` under the full iid channel. This is a lower bound on the probability of its syndrome. The witnesses were chosen to show the mechanism. The panel does not estimate their frequency in an iid sample.

| Fixture | Nonidentity error sites | BP4 / sectors obstructed | Valid settings at 50 | Valid settings with native grid extended to 200 |
| --- | --- | --- | ---: | ---: |
| Bell3 | X on 0 | Both | 0 | 0 |
| Toric d=2 | Z on 0 | Both | 0 | 0 |
| Toric d=3 | X on 0, 1 | Both | 0 | 0 |
| Toric d=3 | X on 0 and Y on 1 | Sectors | 7 | 7 |
| Toric d=4 | Z on 0, 1 | Both | 0 | 0 |
| Toric d=8 | Z on 0–3 | Both | 0 | 0 |
| 4D toric L=2 | Z on 0, 24 | Both | 0 | 13 |
| BB72 | X on 0, 3, 6, 9 | Both | 0 | 0 |
| Gross | X on 3, 6, 12, 15, 18, 24 | Both | 0 | 0 |
| Color d=3 | X on 0 | Neither | 17 | 17 |

The two paper sector controls keep their 50-sweep cap in the extended run. The sector-mixed entry chooses the first valid result independently in each sector, using the applicable cap for each setting. The 4D toric strip has 13 valid extended outputs among the 17 entries, including the derived sector-mixed entry. All valid extended outputs violate at least one of the corresponding certified site-color equalities. The FP64 BP4 replay first detects a within-color belief range at sweep 2. Undamped sum-product first splits the hard decision at sweep 68 and first satisfies the syndrome at sweep 82. With damping .5 both occur at sweep 56. The row sums in the certificate are computed in GF(2), so finite-precision arithmetic in the decoder does not affect their verification.

At total `p=.06`, the 4D strip's single-word lower bound is \(1.19\times10^{-6}\), BB72's is \(2.38\times10^{-9}\), and Gross's is \(1.25\times10^{-14}\). A checked syndrome-preserving matrix automorphism swaps each of these representatives with an equal-weight representative in a different logical class. This also pairs the whole logical classes at equal posterior mass because the prior is invariant under the permutation and the permutation preserves the stabilizer group. These paired classes can have arbitrary rank in the posterior. The corresponding checked Bell3 swap stays in the same class.

The rescue comparison uses four fixed addresses each for PriorTilt and Relay. On BB72, Beam, four PriorTilt trials, two Relay trials, and aSCED returned syndrome-valid words. All selected a different logical class from the planted physical error. On Gross, Beam returned the exact planted word, and one PriorTilt trial returned a syndrome-valid word in a different logical class. The logical labels measure each correction relative to the listed witness. Equal posterior mass between paired classes means the reference choice matters to this comparison.

## Exact posterior cross-check

Enumerating all \(4^n\) errors on Bell3, toric d=2, and color d=3 gives 64 reachable syndromes per code. The full-portfolio obstruction is present for 63 Bell3 syndromes, 55 toric syndromes, and zero color syndromes. Their unconditional masses at total \(p=.06\) are .307316, .276522, and zero, respectively. These are exact-arithmetic obstruction masses under the full prior. The enumerator groups each syndrome fiber by logical class. A Bell-factor calculation independently verifies the Bell3 obstructed mass, the fixture likelihood, and its product-marginal syndrome mass.

For a syndrome \(s\), let \(\pi_c=P(c\mid s)\). For a class fiber \(F_{s,c}\), let \(Q_{s,c}\) be the independent site product of its exact class-conditional marginals. The MAP-class deficit `D_ind_class_exact` is \(-\log_2 Q_{s,c_\star}(F_{s,c_\star})\) for a maximum-mass class \(c_\star\). At the declared integer percentage rates, class weights have integer numerators with a common denominator of \(300^n\). At equal integer numerators, the lexicographically first packed logical label wins. The syndrome deficit `D_ind_syndrome_exact` is \(-\log_2 Q_s(F_s)\), where \(Q_s\) uses the exact marginals conditioned only on the syndrome. The archive also records a diagnostic that averages class product acceptances, with deficit \(-\log_2\sum_c\pi_c Q_{s,c}(F_{s,c})\). All deficits below are in bits.

| Fixture at p=.06 | Exact syndrome mass | Syndrome deficit | MAP-class deficit | Mixture of class acceptances deficit |
| --- | ---: | ---: | ---: | ---: |
| Bell3 single X | .030062 | 1.067924 | 1.067924 | 1.067924 |
| Toric d=2 half path | .026654 | 1.083138 | .008075 | .018290 |
| Color d=3 single X | .014747 | .287220 | .010913 | .097845 |

For the toric fixture, the two largest logical classes each have posterior mass .487279. The syndrome-conditioned site marginals have a product deficit of 1.083138 bits while the selected MAP class has a deficit of .008075 bits. Both that fixture and Bell3 have an exact site-wise MAP word outside the syndrome fiber.

Replay from the repository root with the survey environment.

```bash
PYTHONPATH=src:scripts:../survey_bp/src ../survey_bp/.venv/bin/python scripts/depol_stress_symmetry.py
```

The complete partitions, quotient witnesses, finite-run corrections, and physical and logical outcomes are in [witness-panel.json](witness-panel.json). [exact-small.json](exact-small.json) gives the enumerated counts and posterior metrics at all three rates.
