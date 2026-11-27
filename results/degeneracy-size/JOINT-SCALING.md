# When logical recovery improves and physical leaders tie

Consider one binary CSS sector, independent X errors of rate \(0<p<1/2\), and perfect syndrome measurements. The drawn error \(E\) determines \(C=E+S_X\). In this note \(D\) is the event that **at least two distinct vectors minimize weight in \(C\)**. Let \(F_n(p,t)=\Pr(R\ge t)\), where \(R=q^{w_2-w_1}\), \(q=p/(1-p)\), and the first two physical weights count multiplicity. Write \(L_n(p)\) for the Bayes logical **block** error, and \(B\) for failure of a syndrome-based logical MAP decision. Thus \(F_n(p,1)=\Pr(D)\) and \(L_n(p)=\Pr(B)\).

Two limits answer different questions. At fixed positive noise, local ties become typical on the square torus, even among the rare logical failures. When noise decreases with block length, the channel has a crossover at which one can prescribe the fraction of draws in it while logical failure still tends to zero.

The [infinite-family and Pauli extension](INFINITE-PAULI-FAMILY.md) proves the cubic HGP coefficient, treats independent site-dependent Pauli priors, and gives dilute and fixed-noise results for an intrinsically non-CSS family.

## What a half stabilizer proves

If \(E\) occupies half of a weight-\(2h\) stabilizer \(s\), then \(E\) and \(E+s\) have the same likelihood. For \(m\) disjoint weight-\(2h\) generators the probability of at least one exact half in the draw is \(1-[1-\binom{2h}{h}p^h(1-p)^h]^m\). Both equal-weight representatives are leaders if \(E\) is a minimum of its class. This extra hypothesis matters on the torus itself. Choose \(E\) to be the product of the stars immediately east and west of one vertex on a torus of distance at least five. It occupies exactly two edges of the central star. Both equal-weight representatives belong to the identity class, whose unique leader has weight zero.

There is a family-level counterexample to an inference from bounded stabilizer weight alone. Take \(m\) qubits with adjacent \(X_iX_{i+1}\) generators on a path and no Z checks. The X stabilizer space consists of all even vectors. The even class has the unique zero leader, and the odd class has \(m\) weight-one leaders. For \(m\ge2\),
\[
 F_m(p,1)=[1-(1-2p)^m]/2\ \longrightarrow\ 1/2.
\]
A packing of disjoint adjacent pairs nevertheless sees a half flip with probability tending to one. This example has X distance one. It isolates exactly the insufficiency of the weight assumption.

A weaker conclusion holds for *every* code with \(m\) disjoint X stabilizers of weights at most \(w\). Given any class, take one maximum-posterior physical error \(e\). Its orbit under those \(m\) flips contains \(2^m\) distinct representatives. Flipping any subset of \(j\) changes the weight by at most \(jw\). Summing their likelihoods gives
\[
 \max_e P(e\mid C)\ \le\ (1+q^w)^{-m}.
\]
Even an oracle that reveals the true class can leave exponentially little posterior mass on the best individual representative. The gap statistic answers the additional question of whether the two highest individual masses coincide.

## I. Fixed positive noise on the periodic square torus

**Theorem.** Write \(n=2d^2\). For every fixed \(0<p<1/2\) and every fixed \(j>0\),
\[
 1-F_n(p,1)=o\!\left(L_n(p)^j\right),\qquad
 \Pr(D\mid B)\longrightarrow1,\qquad
 \frac{\Pr(B\mid D)}{L_n(p)}\longrightarrow1 .
\]
Throughout the operational subthreshold regime, where \(L_n(p)\to0\), the trajectory \((L_n,F_n)\) tends to \((0,1)\). The previous elementary cycle bound supplies a self-contained sufficient interval \(0<p<(1-\sqrt{8/9})/2\). The statement about conditioning also holds at rates for which the logical risk stays positive.

**Why the tie bound holds without enumerating a patch.** A minimum with two occupied incident edges can be changed into another minimum by a star flip. Three or more would allow a strict improvement. Hence a unique minimum restricts to a matching on every open patch. For an open \(b\)-by-\(b\) square of vertices, all \(2^{(b-1)^2}\) internal plaquette syndromes are attainable. The facial boundary rows are independent over GF(2), since any nonempty set of faces has a nonempty boundary. The number \(M_b\) of matchings satisfies \(\lim b^{-2}\log M_b=h_{\rm MD}<\log 2\) by the square-lattice monomer–dimer entropy bound (\(h_{\rm MD}\simeq0.66280\)). Therefore for some fixed \(b\), \(M_b<2^{(b-1)^2}\). At least one syndrome has no internal matching. It has strictly positive probability under IID noise and forces a tie in *every* compatible class regardless of the exterior. Packing independent patches proves an area-exponential upper bound on the probability of a unique leader. This counting proof only needs the strict entropy inequality. [Friedland and Peled](https://arxiv.org/abs/math/0402009)

**Explicit constants and the joint bound.** Our enumerated five-by-five patch supplies the finite bound \(1-F_n\le U_d=(1-a(p))^{\lfloor d/5\rfloor^2}\), with \(a(p)\) the measured-exact probability of eight forbidden local syndromes. For the opposite inequality on logical risk, pair each physical error \(e\) with \(e+\ell\) for a fixed nontrivial logical X of weight \(d\). The syndrome agrees and the logical classes differ. Every decision incurs error mass at least the smaller probability in each pair, including when MAP classes tie. Summing over the outside bits and pairing complementary patterns on the logical support gives, for \(K\sim{\rm Bin}(d,p)\),
\[
 L_n(p)\ge b_d(p)=\Pr(K>d/2)+\tfrac12\Pr(K=d/2)\ge p^d .
\]
Thus \((1-F_n)/L_n^j\le U_dp^{-jd}\to0\). In particular \(\Pr(D^c\mid B)\le U_d/b_d\), and Bayes' identity \(\Pr(B\mid D)/L_n=\Pr(D\mid B)/F_n\) finishes the proof. The exponents come from a two-dimensional packing and a one-dimensional logical operator. The patch constant is small at working distances, so the limit gives no license to replace a finite-size conditional probability by one. [Finite certificate](patch-certificate.json) · [Earlier bounds and definitions](THEORY.md)

**A directly observable consequence.** If \(D_{\rm MAP}\) uses the physical leaders in a syndrome-selected MAP class, couple it to the actual-class event \(D\) using the same draw and the same MAP tie break. The events agree whenever the logical decision succeeds, so \(|\Pr(D_{\rm MAP})-F_n|\le L_n\). This transfers a true-class statistic to a syndrome-selected class in the low-logical-risk regime. The patch argument is stronger for a fixed toric syndrome because its obstruction applies to all classes.

**Posterior confidence on the same draw.** Write \(\pi_C(s)=P(C\mid s)\). Conditional on \(s\), the actual class is drawn from \(\pi\), hence
\[
 {\mathbb E}[1-\pi_{C(E)}(s)\mid s]=1-\sum_C\pi_C(s)^2
 \le 1-\max_C\pi_C(s)^2\le 2(1-\max_C\pi_C(s)).
\]
Markov's inequality and the patch bound yield, for every \(\delta>0\),
\[
 \Pr\{\,\pi_{C(E)}(s)\ge1-\delta\ \text{and}\ D\,\}
 \ \ge\ 1-2L_n/\delta-U_d .
\]
At the same time, a packing of \(m=\lfloor d/2\rfloor^2\) nonadjacent stars gives \(\max_e P(e\mid s)\le(1+q^4)^{-m}\) for every observed syndrome, by the orbit inequality. Thus below threshold the true logical class carries nearly all posterior mass on typical draws, its two physical leaders tie, and the posterior of even the best individual physical representative tends to zero. These are simultaneous statements about the original posterior.

## II. A dilute scaling law for the whole cutoff lattice

Let a family have bounded-degree qubit adjacency through Z checks (two qubits are neighbors if they share a Z check). Suppose the minimum nonzero X stabilizer weight is the **fixed even** integer \(w=2h\), and the X logical distance \(d_X\to\infty\). For \(1\le r\le h\), let \(A_{n,r}\) count **distinct sets of \(r\) qubits contained in some weight-\(w\) X stabilizer**. Count supports in the full stabilizer group and deduplicate sets occurring in several stabilizers. Assume \(A_{n,r}=\Theta(n)\) for the level studied.

**Theorem.** Along any sequence with \(p_n\to0\) and \(A_{n,r}p_n^r\to\lambda<\infty\),
\[
 \boxed{\quad \big(L_n(p_n),F_n(p_n,q_n^{\,w-2r})\big)
       \longrightarrow \big(0,1-e^{-\lambda}\big).\quad}
\]
The case \(r=h\) describes exact ties. Smaller \(r\) gives the other weight-gap cutoffs. For a target coverage \(0<u<1\), setting \(p_n\sim[-\log(1-u)/A_{n,r}]^{1/r}\) attains it asymptotically. The result is a moving-noise contour. Its proof controls the difference between a planted overlap and a tie or near-tie between actual leaders.

**Proof.**

1. Every zero-syndrome support splits into disjoint connected zero-syndrome components. Each Z check meets at most one component. For large \(n\), \(d_X>w\), so every component has size at least \(w\), and every size-\(w\) component is a stabilizer. In particular each minimum stabilizer is connected. In a graph of maximum degree \(\Delta\), there are at most \(nK^\ell\) connected supports of size \(\ell\) for a fixed \(K\), for example \(K=\max(2,\Delta)^2\) by a depth-first walk on a spanning tree.
2. Put \(t=w-2r\) in weight units. Call a draw bad if any size-\(w\) component can *decrease* its weight, or if any connected zero-syndrome support of size \(\ell>w\) can change its weight by at most \(t\). The first event costs \(O(np^{h+1})\). At \(\ell=w+j\) the second requires at least \(r+\lceil j/2\rceil\) occupied bits on that support, with probability at most \(2^{w+j}p^{r+\lceil j/2\rceil}\). Summing the connected-support bounds, grouping \(j=1,2\), then \(3,4\), and so on, gives \(O(np^{r+1})\) at sufficiently small \(p\), uniformly in \(n\).
3. Outside that bad event, every component changes the weight by a nonnegative amount. Thus the injected error itself is minimum in its class. A stabilizer achieving cost \(\le t\) must contain a component of cost \(\le t\). That component has size \(w\) and at least \(r\) occupied qubits. Conversely, an occupied \(r\)-subset in a minimum stabilizer immediately gives a distinct representative of cost \(\le t\). This proves equivalence of the two events outside an exceptional set of probability \(O(np^{r+1})\).
4. Count the fully occupied distinct \(r\)-subsets. Their indicators have mean sum \(\mu=A_{n,r}p^r\) and are independent on disjoint supports. Each indicator overlaps only boundedly many others by locality and fixed \(w\). Two different overlapping sets require at least \(r+1\) occupied bits. The dependency-neighborhood Poisson bound on the zero-count probability gives an error \(O(n p^{2r}+n p^{r+1})\) from \(e^{-\mu}\). At the stated scaling this and the exceptional probability vanish. In particular, for small \(p\) the absolute coverage error from \(1-e^{-A_{n,r}p^r}\) is \(O(np^{r+1})\). The constants depend on \(w,\Delta\). [Arratia, Goldstein and Gordon, Theorem 1](https://dornsife.usc.edu/larry-goldstein/wp-content/uploads/sites/221/2023/06/AGG-1.pdf)
5. To bound \(L_n\), consider a minimum-weight syndrome decision. If it fails, one connected component of its residual with \(E\) is a nontrivial logical of size \(\ell\ge d_X\). Flipping this component gives an admissible correction, so its support contains at least \(\ell/2\) actual errors. With \(z=2K\sqrt{p(1-p)}<1\), a union bound gives \(L_n\le n z^{d_X}/(1-z)\). At the stated scaling \(p=O(n^{-1/r})\) and \(d_X\to\infty\), so this tends to zero. The ideal decision has risk no larger than the minimum-weight decision. [Connected-support bounds for quantum LDPC decoding](https://arxiv.org/abs/1208.2317)

### Predictions for the measured families

- **Periodic square surface.** For \(d\ge3\), \(w=4\), \(A_{n,1}=2d^2\) and \(A_{n,2}=6d^2\). At \(p=c/d\), exact-tie coverage tends to \(1-e^{-6c^2}\), and the half-coverage contour is \(p\sim0.339889/d\). At the earlier scale \(p=c/(2d^2)\), coverage of ratio \(q^2\) tends to \(1-e^{-c}\). The intermediate noise scales separate the onset of near-ties from the onset of exact ties.
- **Inverse cutoff on the torus.** At \(p=c/d\) with \(c>0\), \(F_n(p,q^2)=1-P(E\in S_X)\to1\). Indeed, the identity class requires even parity on a packing of order \(d^2\) edge-disjoint plaquettes, each of which is odd with probability \([1-(1-2p)^4]/2\). For target \(u<1-e^{-6c^2}\) the largest covering cutoff is eventually 1. For \(1-e^{-6c^2}<u<1\) it is eventually \(q^2\). The boundary case requires finite-size corrections.
- **BB and cyclic HGP.** The five measured BB instances have \(w=6\) and counts \((A_{n,1},A_{n,2},A_{n,3})=(n,15n/2,10n)\). The two larger cyclic HGP examples have the same counts. If an infinite growing-distance sequence preserves these properties, the three onset scales are \(n^{-1},n^{-1/2},n^{-1/3}\), and the tie curve at \(p=c n^{-1/3}\) tends to \(1-e^{-10c^3}\). HGP18 has 276 tied triples instead of \(10n=180\). Finite BB/HGP census data establish the coefficients for the listed instances only. [Exact support census](shells.json)

### Finite-size control for the toric tie curve

For \(d\ge9\) there are \(6d^2\) two-edge subsets on stars. Each overlaps ten other such subsets. For \(p=c/d\), \(\mu=6c^2\), a bound on the absolute difference between the actual tie probability and \(1-e^{-\mu}\) is
\[
 \min(1,1/\mu)\,6d^2(11p^4+10p^3)
 +d^2(4p^3-3p^4)
 +2d^2\Pr[{\rm Bin}(6,p)\ge3]
 +\frac{4d^2 z^8}{3(1-z)},\qquad z=6\sqrt{p(1-p)}<1 .
\]
The first term is the zero-count Poisson approximation. For the others, decompose a stabilizer into edge-disjoint simple cycles in the dual square lattice. A star with three or more flips can lower the weight. There are \(2d^2\) six-edge domino boundaries and every remaining simple cycle has length at least eight. Count the latter by nonbacktracking walks and use the binomial half-tail bound. Outside these exceptions the draw is minimum and a tie is equivalent to some occupied pair on a star. For fixed \(c\) the displayed bound is \(O_c(1/d)\). At \(d=10{,}000\), \(p=0.34/d\), it certifies **49.9507–50.0946%** tie mass while the elementary logical-risk bound is below \(10^{-14553}\). This is a deterministic inequality evaluated at that size. [Finite bounds by distance and noise](toric-dilute-bounds.csv)

## III. Finite-size joint evidence and interpretation

For a tie-broken ideal class decision, the joint mass on a syndrome is the sum of the masses of its tied-leader classes that the decision misses, averaging over any random MAP tie break. Multiplying syndrome-level Bayes risk by the injected-class tie indicator as though they were conditionally independent would generally give the wrong joint law. We used complete class weight spectra, exact integer arithmetic at rational \(p\), and uniform tie breaking among maximizing logical classes.

| Toric distance at \(p=0.06\) | Tie probability | Ideal logical error | Fraction of ideal failures in ties | Risk of failure given a tie / overall risk |
|---|---:|---:|---:|---:|
| 2 | 7.53% | 21.29% | 25.99% | 3.45 |
| 3 | 14.27% | 8.83% | 61.81% | 4.33 |
| 4 | 23.43% | 9.96% | 50.21% | 2.14 |

The distance-three channel captures almost 62% of failures on 14% of draws. At large distance and fixed positive subthreshold noise the capture fraction approaches one, while its relative risk approaches one as well. A channel that covers almost the whole population has little asymptotic ability to identify which individual draws fail. In the dilute crossover, \(|\Pr(D\cap B^c)-F_n(p,1)|\le L_n\) instead shows that any prescribed limiting tie coverage can coexist with almost certain logical success. [Exact joint data at four rates](toric-joint-exact.csv) · [Reproducible calculation](../../scripts/verify_degeneracy_scaling.py)

## Candidate contributions and priority

1. **A probability surface with an operationally defined sampling law.** The statistic is the top-two physical posterior ratio within the *drawn class*, averaged over physical noise. Inverting this surface defines a coverage contour. The MAP-class coupling gives it a syndrome-based counterpart whose discrepancy is bounded by ideal logical risk.
2. **A joint fixed-\(p\) trajectory and rare-event statement.** The probability of a unique toric leader vanishes faster than every power of logical error. This yields both asymptotic failure capture and loss of relative-risk enrichment. The entropy argument gives existence of a local obstruction independently of the archived finite search.
3. **A quantitative cutoff hierarchy.** The dilute theorem ties each gap cutoff to a deduplicated combinatorial coefficient \(A_{n,r}\), a scale \(p\asymp A_{n,r}^{-1/r}\), and the limiting channel mass. It explicitly bounds errors from draws that have a local overlap but whose class leaders are different.
4. **A computable surface-code contour.** The constants \(6\) in the exact-tie law and \(\sqrt{\log 2/6}\) on the half-coverage line, together with a finite-distance remainder and exact joint tables, make the scaling claim testable without fitting an exponent.

These are candidate contributions of this formulation. Stabilizer degeneracy, entropy of alternative paths, class partition functions and zero-temperature multiplicity already have substantial precedents. Stace and Barrett incorporate path degeneracy in surface decoding. Hammar and colleagues count light representatives by equivalence class. Wichette and colleagues explicitly discuss stabilization at equal weight and how multiplicities change the logical performance of maximum-probability decoders. These works are close enough that any priority claim should specify the sampled-class coverage law, its joint limit or the precise Poisson contour. The targeted comparison here does not establish historical priority. [Stace and Barrett](https://arxiv.org/abs/0912.1159) · [Hammar et al.](https://arxiv.org/abs/2112.01977) · [Wichette et al., section V](https://arxiv.org/html/2505.15758v2)

## Next steps for the theory

1. **Certify an infinite BB or HGP sequence.** Specify the polynomial or constituent sequence. Prove the X distance diverges, determine the minimum weight in the full X stabilizer group, and count overlaps of minimum supports. An asymptotic \(A_{n,3}/n\to a>0\) is enough to replace the measured five-point coefficient by a theorem with limit \(1-e^{-ac^3}\).
2. **Prove fixed-positive-noise saturation beyond the torus.** Seek bounded local syndromes incompatible with every configuration meeting *each* local weight-\(w\) generator in fewer than \(w/2\) occupied bits. Prove the syndrome is attainable, local checks determine it, and independent copies can be packed. If \(m_n\) such patches occur with individual probability at least \(a(p)>0\), and a nontrivial logical of weight \(\ell_n=o(m_n)\) exists, the same proof gives \(1-F_n=o(L_n^j)\) for every fixed \(j>0\). Failure to find a small forbidden patch leaves the family question open.
3. **Sharpen the finite-size crossover.** Compute the first correction in \(1/d\) from overlapping occupied pairs, strict-majority stars and six-edge contours. Along \(p=c/d\), compare exact arithmetic or certified samples at fixed \(c\) with the explicit remainder. This would locate the 50% contour at practical distances and resolve how the inverse behaves at equality.
4. **Measure multiplicity and the logical conditioning directly.** Count the number of minimum representatives by syndrome and class. On the dilute torus, test and then prove the stronger distributional claim that the multiplicity approaches \(2^J\) with \(J\sim{\rm Poisson}(6c^2)\). For joint failure masses, retain the class chosen on logical ties and the class-specific physical gap.
5. **Extend to nonuniform priors.** Establish a small-gap law for sums of qubit log odds on a stabilizer with an explicit positive tolerance. Generic continuous priors lift exact equalities, so this step needs an explicit order of limits in size, noise and tolerance. It would give the near-tie cutoff a role even off the uniform-noise lattice.

The fixed-\(p\) statements concern every fixed \(0<p<1/2\). At \(p=0\) the error is deterministic, at \(p=1/2\) the supported vectors are equiprobable, and \(p_n\to0\) must be analyzed jointly with size. Theorems here concern perfect-syndrome binary code capacity.
