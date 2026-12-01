# Phase 14 results

Implemented a conditional sampler, a full measured-syndrome screen and indexed replay for IID depolarizing data noise with perfect CSS measurements. Sixteen native symmetric settings and a mixed-sector readout define a 50-sweep benchmark. Five intervention methods were evaluated for original-syndrome validity and logical correctness. Eleven code instances cover stabilizer states, surface and color codes, HGP, exploratory BB, BB72 and Gross144.

The independent expanded search at 6% admitted eight of 16,384 BB72 draws and thirteen of 16,384 Gross144 draws. Every one of the five BB72 admissions with dual symmetry certificates was logically recovered in at least one intervention trial. The other three resisted every tested intervention. On Gross144 at 6%, Beam corrected all 41 planted admissions and zero of thirteen natural admissions. All 64 reachable syndromes of the seven-qubit color code passed at least one symmetric setting at each studied rate.

See the [report](../../../results/depol-stress/REPORT.md), [reproduction guide](../../../results/depol-stress/README.md) and [verification](14-VERIFICATION.md).
