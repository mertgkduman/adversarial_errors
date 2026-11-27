# An infinite coefficient theorem for HGP codes and a Pauli channel law

For every multiple \(L\) of three with \(L\ge15\), the cyclic HGP constructed below has parameters \([[2L^2,8,2L/3]]\) and exactly \(10n\) distinct half-supports of minimum X stabilizers, \(n=2L^2\). At \(p=c n^{-1/3}\) under IID X flips, its ideal logical block error tends to zero and the probability of two physical leaders tied in the drawn class tends to \(1-e^{-10c^3}\).

The same family under full IID depolarizing noise has exponent \(20c^3/27\), with \(p\) the *total* per-qubit Pauli error probability. More generally, removal of the CSS and uniform-noise assumptions gives a cutoff-dependent sum over **Pauli-labeled error patterns**. A second explicit infinite family, intrinsically non-CSS under single-qubit Clifford transformations, gives exponent \(356c^3/33\) for depolarizing noise and exact, different coefficients for site-dependent Pauli priors. All results use independent faults and perfect syndrome measurements.

## 1. Construct the HGP and prove its distance

Take the binary length-\(L\) circulant with polynomial \(1+x+x^2\) as the classical constituent in both directions. Its zero-syndrome recurrence \(v_{i+2}=v_i+v_{i+1}\) gives two free initial bits. Each nonzero solution repeats a length-three word with two ones. The transpose has the same parameters. Thus the classical codes have dimension two and distance \(2L/3\). This self-product uses a different circulant from the earlier length-450 C2 instance. It is an HGP and also has a two-block bivariate-bicycle presentation. [HGP construction of Tillich and Zémor](https://arxiv.org/abs/0903.0566)

Here is a direct quantum proof. Let \(A=\mathbb F_2[x]/(x^L-1)\), \(B=\mathbb F_2[y]/(y^L-1)\), \(R=A\otimes B\), \(a=1+x+x^2\) and \(b=1+y+y^2\). Put the X stabilizers in the form \((af,bf)\), \(f\in R\). The Z stabilizers are \((\bar b g,\bar a g)\), where the bar reverses the shifts. Their symplectic pairing vanishes, and a pure X word \((u,v)\) commutes with the Z checks precisely when \(bu=av\). Each stabilizer map has kernel dimension four, since \(\ker a\cap\ker b=(\ker_A a)\otimes(\ker_B b)\). Hence \(k=2L^2-2(L^2-4)=8\).

Reduce \(bu=av\) modulo \(a\). A nonzero image of \(u\) can be contracted with a linear functional on \(A/aA\) to a nonzero word of \(\ker_B b\). This requires at least \(2L/3\) nonempty rows of \(u\). Reducing \(v\) modulo \(b\) gives the same bound on its columns if its image is nonzero. If both images vanish, write \(u=af_0\). Then \(v+bf_0\) belongs to \((\ker_A a\otimes B)\cap(A\otimes bB)=\ker_A a\otimes bB\). It equals \(bf_1\) with \(af_1=0\). Thus \((u,v)=(a(f_0+f_1),b(f_0+f_1))\) is a stabilizer. Conversely, \(u=1\otimes v_0,\ v=0\) for nonzero \(v_0\in\ker_B b\) attains weight \(2L/3\) and has nonzero image modulo \(a\). Reversing both axes and exchanging the blocks gives the Z-sector result. A mixed Pauli logical has at least the weight of a nontrivial sector projection.

## 2. Classify every stabilizer of weight at most six

Take any nonzero pure X normalizer element \((u,v)\) of weight at most six. Across both blocks it occupies at most six \(x\)-coordinates and six \(y\)-coordinates. On a cyclic axis of length \(L>12\), each axis therefore has two consecutive empty coordinates. Translate the axes so both final positions are empty. The equality \(bu=av\) now holds as an equality of ordinary polynomials because neither side wraps. In \(\mathbb F_2[x,y]\), \(a(x)\) and \(b(y)\) are coprime. Hence \(u=af,\ v=bf\) for a finite polynomial \(f\).

Let \(s\) and \(j\) count the nonempty rows and columns of \(f\). Each nonempty row of \(af\) has at least two terms, since a nonconstant polynomial with nonzero constant term such as \(a\) cannot divide a monomial. Each nonempty column of \(bf\) likewise has at least two. Therefore \(2(s+j)\le6\). If \((s,j)=(1,2)\), the two columns of \(bf\) already have three terms each, and \(af\ne0\). The transposed case is identical. Only \((1,1)\) remains. Thus \(f\) is a monomial, and the word is exactly one translated weight-six X generator. This argument also excludes hidden lighter products of arbitrarily many generators on the finite torus.

Reflection and block exchange classify pure Z words. A mixed normalizer word of weight at most six would need pure X and Z projections of weight six on the same support. An X row and a Z row intersect on at most one site in each qubit block, since their triples follow perpendicular axes. This rules out the mixed word. Thus the full minimum Pauli stabilizer weight is six and its minimum elements are exactly the \(L^2\) X rows and \(L^2\) Z rows.

Two different X rows have at most two common qubits. Hence no triple is counted twice and
\[
 A_{n,3}^{X}=\binom63 L^2=20L^2=10n .
\]
For comparison \(A_{n,1}^{X}=n\), while \(A_{n,2}^{X}=13n/2\). Each horizontal or vertical consecutive pair in its own block appears twice, accounting for \(2L^2\) duplicate pair incidences in \(15L^2\) total. The triple coefficient agrees with the five measured BB instances; the pair coefficient distinguishes the geometries. The preceding binary dilute theorem applies with all hypotheses now proved for this sequence. At fixed target mass \(u\), the exact-tie contour is \(p\sim[-\log(1-u)/(10n)]^{1/3}\). [Binary dilute theorem](JOINT-SCALING.md) · [Independent full census of 15,086,400 input triples at \(L=15\)](infinite-pauli-checks.json)

## 3. A stabilizer theorem for nonuniform Pauli priors

Work in the phase-free \(n\)-qubit Pauli group. A physical draw \(E\) has class \(E\mathcal S\), with \(\mathcal S\) the full stabilizer. The ratio \(R\) is the probability of the second most likely distinct word divided by that of the first in this class. The same ratio holds after conditioning on the syndrome. Write the per-site independent law as
\[
 P_i(a)/P_i(I)=t\,\rho_{i,a},\quad a\in\{X,Y,Z\},\qquad
 0<m\le\rho_{i,a}\le M<\infty .
\]
The odds may depend on site, Pauli letter and blocklength. The channel can have different total error probabilities on different qubits. Set \(b(v)=\prod_{i:v_i\ne I}\rho_{i,v_i}\). Up to a common normalizer the word likelihood is \(t^{|v|}b(v)\).

Suppose the graph connecting qubits that share a stabilizer generator has uniformly bounded degree, the quantum distance tends to infinity, and the minimum nonidentity stabilizer weight is a fixed \(w\ge2\). Put \(h=\lceil w/2\rceil\). The theorem allows non-CSS generators and overlapping half-patterns.

**Fixed-cutoff theorem.** Fix \(0<\tau\le1\), \(c>0\) and \(t=c n^{-1/h}\). For each labeled input word \(\alpha\) of weight \(h\), consider
\[
 {\cal V}(\alpha)=\{v\in\alpha\mathcal S:\ |v|\le h\}.
\]
Use only words with at least two members in this set. Sort their scores \(t^{|v|}b(v)\), counting distinct words, and call the runner-up/leader ratio \(m_t(\alpha)\). Count each distinct **input** \(\alpha\) once. Define
\[
 \Lambda_n(\tau)=t^h\sum_{\alpha} b(\alpha)\,
                    {\bf1}\{m_t(\alpha)\ge\tau\}.
\]
Then
\[
 \Pr(R\ge\tau)=1-\exp[-\Lambda_n(\tau)]+o(1),\qquad L_n^{\rm ideal}=o(1).
\]
An ordinary limit follows whenever \(\Lambda_n\) converges. Finite-\(n\) marks and inclusive comparisons handle exact equalities and atoms at the cutoff. For even \(w\), every member of each such set has weight \(h\). For odd \(w\) there can be a lower-weight rival. There is at most one, since two such rivals could differ on at most \(2h-2<w\) sites.

**Proof.**

1. Any normalizer word splits into commuting-with-the-checks components on disjoint supports in the qubit graph. Each bounded-size nonidentity component is a stabilizer for sufficiently large \(n\) by the distance hypothesis. A word relating \(\alpha\) to another member of \({\cal V}(\alpha)\) has weight between \(w\) and \(2h\), and must change every occupied letter of \(\alpha\): retaining even one identical nonidentity letter would give weight at most \(2h-2<w\). Its support is connected since \(2w>2h\). Thus the candidate input patterns and their alternatives occur in bounded neighborhoods, with \(O(n)\) patterns and bounded overlap degree.
2. For any fixed phase-free Pauli word \(G\) of weight \(\ell\), the likelihood ratio \(Q_G=P(EG)/P(E)\) satisfies
\[
 \Pr(Q_G\ge v)\le v^{-1/2}{\mathbb E}\sqrt{Q_G}
 =v^{-1/2}\prod_{i\in{\rm supp}G}\sum_{a} \sqrt{P_i(a)P_i(aG_i)}
 \le v^{-1/2}(C\sqrt t)^\ell .
\]
At one site two terms pair the identity with \(G_i\), and the other two pair nonidentity letters. The constant depends only on the odds bounds. The number of connected *labeled* supports of length \(\ell\) is at most \(nK^\ell\) for fixed \(K\), by traversing a spanning tree and allowing three labels per vertex. Summing at \(v=\tau\) over \(\ell>2h\) gives \(O_\tau(nt^{h+1/2})=o(1)\).
3. A support of size \(w,\ldots,2h\) with more than \(h\) occupied sites costs \(O(nt^{h+1})\) in total. With fewer than \(h\) errors a multiplication strictly increases weight, so its bounded-size likelihood ratio is below \(\tau\) for small \(t\). With exactly \(h\) sites occupied the competitive alternatives are precisely the local orbit above. With probability \(1-O(nt^{h+1})\), active *distinct* inputs have separated candidate neighborhoods and there are no extra faults in them. Indeed, nearby compatible distinct inputs require at least \(h+1\) occupied sites and only boundedly many neighbors are possible per input. Incompatible label assignments have probability zero.
4. On this good event maximize the likelihood by taking the best completion independently in each active neighborhood. Any other class word decomposes relative to the draw into disjoint normalizer components. Components with ratio at least \(\tau\) come from the local orbits, and at most one such component can use a given input since they all touch its support. Components outside these orbits with ratio below \(\tau\) cannot bring the word within \(\tau\) of the optimum: the remaining factors are bounded above by the product of their local maxima, each at least the unchanged choice. Every combination of local choices is attained by multiplying stabilizers. Thus a competing leader lies within cutoff precisely when some active input has \(m_t(\alpha)\ge\tau\). This step also treats orientations where the rival beats the injected word.
5. A marked input occurs with probability \(t^h b(\alpha)(1+O(t))\). Indicators on disjoint input supports are independent. The sum over joint occurrences of distinct overlapping marked inputs is \(O(nt^{h+1})\), and the sum of neighboring products is \(O(nt^{2h})\). The dependency-neighborhood Poisson zero-count bound gives the stated exponential. [Arratia, Goldstein and Gordon, Theorem 1](https://dornsife.usc.edu/larry-goldstein/wp-content/uploads/sites/221/2023/06/AGG-1.pdf)
6. A syndrome maximum-likelihood **physical** correction in the wrong class has a residual component that is logical, of weight at least \(d\). Removing that component compares its local word to the true local error, so \(Q_G\ge1\) for that component. The bound from step 2 gives \(L_n^{\rm ideal}\le n(KC\sqrt t)^d/(1-KC\sqrt t)\) once the denominator is positive. This vanishes as \(d\to\infty\) on the stated power-law scale. The ideal logical decision can always use the class of the physical decision. [Stabilizer formalism](https://arxiv.org/abs/quant-ph/9705052) · [Connected-support decoding bounds](https://arxiv.org/abs/1208.2317)

**Other cutoff scales.** For \(1\le r<w/2\) take \(t=c n^{-1/r}\) and cutoff \(v=Tt^{w-2r}\) with fixed \(T>0\). Enumerate distinct labeled \(r\)-subwords \(\alpha\) of weight-\(w\) stabilizers \(G\), with the letters on the selected sites agreeing with \(G\). Count \(\alpha\) if
\[
 \max_{G\ {\rm extending}\ \alpha}\ b(\alpha G)/b(\alpha)\ \ge T .
\]
With \(\Lambda=t^r\sum_{\rm counted}b(\alpha)\), coverage is \(1-e^{-\Lambda}+o(1)\) and logical failure vanishes. To verify the modification, step 2 sums to \(O(nt^{r+1/2})\) at this moving cutoff for lengths greater than \(w\). A size-\(w\) support with more than \(r\) errors contributes \(O(nt^{r+1})\). To reach the cutoff with \(r\) errors requires all \(r\) letters to *match* the stabilizer. A mismatched nonidentity Pauli remains nonidentity on multiplication and costs an extra power of \(t\). All surviving component ratios are below one, so the draw is a leader and one eligible component suffices. The maximum in the formula handles several completions sharing one input.

## 4. Evaluate the Pauli law on the cyclic family

For homogeneous Pauli noise with total rate \(p=c n^{-1/3}\) and nonzero conditional letter probabilities \((a_X,a_Y,a_Z)\), use \(t=p/(1-p)\), \(\rho_{i,P}=a_P\). Each X half has a complementary X half with identical odds. The same holds for Z. Y cannot match any minimum stabilizer letter in the CSS basis. The exponent is
\[
 10(a_X^3+a_Z^3)c^3 .
\]
Depolarizing noise gives \(20c^3/27\). The restricted binary channel follows directly from section 2, since setting a letter probability to zero removes it from the supported physical space.

For a nonuniform example apply the single-qubit phase gate on the right qubit block. Its X checks now have three X and three Y letters, and its Z checks retain six Z letters. The resulting group is non-CSS in the laboratory basis: a CSS decomposition of a mixed X/Y check would imply a Z stabilizer of weight three. This example is locally Clifford equivalent to the cyclic CSS family. Take the relative odds \((\rho_X,\rho_Y,\rho_Z)=(2,1,1)\) on the left and \((3,1,2)\) on the right. The total error rates are \(4t/(1+4t)\) and \(6t/(1+6t)\), respectively.

For each generator exactly three matched letters have odds factor two and the other three have factor one. A half selecting \(j\) of the enhanced letters has mass factor \(2^j\), multiplicity \(\binom3j^2\) and ratio \(2^{-|2j-3|}\). There are \(n\) minimum generators across X and Z. At \(t=c n^{-1/3}\) the limiting coverage is therefore

| Inclusive similarity cutoff | Limiting coverage |
|---|---|
| \(1/2<\tau\le1\) | \(0\) |
| \(1/8<\tau\le1/2\) | \(1-e^{-54c^3}\) |
| \(0<\tau\le1/8\) | \(1-e^{-63c^3}\) |

This gives an explicit code and positive, fully supported noise law with vanishing exact-tie probability and substantial near-tie probability on the same scale. A universal coefficient 10 for arbitrary priors would contradict this example.

## 5. A cubic law on a family intrinsically outside CSS

Encode each outer HGP qubit in an eleven-qubit \([[11,1,5]]\) shortened dodecacode block. The new length is \(N=11n\), \(k=8\) and \(d_{\rm new}\ge5(2L/3)\). The bounded-weight outer generators lift to bounded weight, and each qubit belongs to boundedly many checks. The code is LDPC. The construction uses a standard additive inner code; the coefficients below concern its physical degeneracy channel. [Calderbank, Rains, Shor and Sloane](https://arxiv.org/abs/quant-ph/9608006) · [Independent published dodecacode weight enumerators](https://link.springer.com/article/10.1007/s10623-019-00609-w)

**Explicit block and finite certificate.** Begin with the 12-qubit circulant graph having neighbor offsets \(\pm1,\pm3,6\). Its graph stabilizer consists of symplectic words \((x,\Gamma x)\). Retain \(x_{11}=(\Gamma x)_{11}=0\), then delete site 11, using zero-based indices. These two independent linear constraints give ten generator bits. Complete enumeration gives the inner stabilizer weight polynomial
\[
 1+198z^6+495z^8+330z^{10}
\]
and minimum weight five in its normalizer outside the stabilizer. The verifier constructs the rows from the graph, checks containment and ranks, and enumerates all 4,096 normalizer vectors. [Executable certificate](../../scripts/verify_infinite_pauli_family.py) · [Counts and witnesses](infinite-pauli-checks.json)

Any concatenated normalizer word commutes with the inner checks in every block. Its induced block logicals form an outer normalizer word. A nonzero induced pattern therefore needs at least six active blocks, each of physical weight at least five. Every full stabilizer of weight six consequently lies inside one block and is one of its 198 weight-six words. If the induced pattern is an outer logical, at least \(2L/3\) blocks are active, proving the distance bound. Conversely, a distance-\(2L/3\) outer logical has a lift of weight at most \(11(2L/3)\).

**Why a local basis change cannot make this family CSS.** The inner stabilizers have minimum weight six and the logicals have minimum weight five. If a local Clifford could turn this inner code into CSS, its Z syndromes would have to distinguish all \(1+11+\binom{11}{2}=67\) X errors of weights zero through two. Otherwise their difference would be a nonidentity normalizer of weight at most four. This needs at least seven independent Z checks. Similarly it would need seven independent X checks, although its entire rank is ten. In the concatenated family the stabilizer subgroup supported on any one physical block is exactly the inner stabilizer, since the outer code has no weight-one stabilizer. For a CSS group, the subgroup on a specified support is itself CSS by taking the X and Z parts of every supported element. Local Cliffords preserve supports, so a CSS form of the concatenation would imply a CSS form for the inner block. Permuting qubits does not change the argument.

**Compute the coefficient.** There are \(\binom{11}3 3^3=4,455\) Pauli-labeled triples per block. Partition them by stabilizer coset. A triple has minimum weight in its class since any lighter rival would differ on at most five sites. Distinct triple representatives of one class have disjoint supports, by minimum stabilizer weight six. The full class count is

| Number of weight-three leaders in a class | Classes | Drawn triples |
|---:|---:|---:|
| 1 | 1,251 | 1,251 |
| 2 | 1,224 | 2,448 |
| 3 | 252 | 756 |

For clarity, the finite algorithm uses the least packed integer in \(\{\alpha g:g\in\mathcal S_{\rm in}\}\) as a coset key and groups all input triples with that key. An independent incidence identity is \(2(1,224)+6(252)=20(198)\). It counts ordered pairs of distinct leaders. The number of **tied input triples** is instead \(2(1,224)+3(252)=3,204\). Thus for total depolarizing error rate \(p=c N^{-1/3}\),
\[
 \boxed{\quad (L_N,\Pr(R=1))\longrightarrow
 \big(0,\ 1-e^{-(356/33)c^3}\big),\qquad
 \frac{356}{33}=\frac{3204}{11\cdot27}.\quad}
\]

**Nonuniform noise on this same intrinsically non-CSS family.** Give successive positions of each block the following triples of odds factors \((\rho_X,\rho_Y,\rho_Z)\): \((2,1,1),(1,2,1),(1,1,3),(2,1,2),(1,1,1)\), repeated cyclically to fill eleven sites. At \(t=cN^{-1/3}\), write the limiting coverage as \(1-e^{-\kappa_\tau c^3}\). Sorting the two or three physical amplitudes in each local orbit and summing the masses of the qualifying inputs gives

| Inclusive cutoff \(\tau\) | \(\kappa_\tau\) |
|---:|---:|
| 1 | \(1231/11\) |
| \(1/2\) | \(5295/11\) |
| \(1/4\) | \(7264/11\) |

Here \(t\) is the odds scale. The **mean total Pauli error probability per site** is \(\bar p=(46/11)t+O(t^2)\). To plot against \(\bar p=cN^{-1/3}\), multiply each displayed coefficient by \((11/46)^3\). The certificate retains the exact input mass at *every* local posterior ratio. Summing the entries at or above any desired cutoff gives its coefficient. [All ratio atoms](infinite-pauli-checks.json)

### A fixed-positive-noise joint result on the intrinsically non-CSS family

A second exact computation enumerates every one of the 4,096 inner stabilizer cosets, grouped into 1,024 syndromes with four logical classes each. Under depolarizing noise **108** syndromes have multiple top physical representatives in *all four* classes, for every \(0<p<3/4\). Under a different, explicitly nonuniform channel, double only the X odds at the first site of every block and use unit factors for all other odds. In that law **30** syndromes force ties in all four classes for every fixed \(0<t<1/2\). Indeed, the odds factor of any inner word is either one or two, so in this interval lower weight always dominates higher weight. The verifier checks all \(4^{11}\) physical words by complete cosets, and provides an example syndrome with all four multiplicities. For the more heterogeneous eleven-site law in the preceding table this particular all-four-classes census yields zero in the sufficiently small \(t\) regime. The dilute proof still applies to it.

For either forcing law, let \(a>0\) be the probability that the inner syndrome is in its forcing set. The blocks draw independent syndromes. Inside any global class, changing an inner representative by an inner stabilizer is always allowed. Thus a global leader must be locally maximal at fixed block class. One forcing syndrome anywhere gives two global leaders. Consequently
\[
 1-F_N(p,1)\le(1-a)^{N/11}.
\]
The notation \(p\) here denotes the fixed channel setting. Pair physical errors with their translates by a dressed nontrivial logical of weight \(O(\sqrt N)\). Outside its support the pair probabilities have identical factors. Taking the identity pattern and the logical pattern on that support gives \(L_N\ge m_p^{O(\sqrt N)}\), with \(m_p>0\) the smallest single-site letter probability. Hence \(1-F_N=o(L_N^j)\) for every fixed \(j>0\). For sufficiently small fixed noise the connected-support risk bound from section 3 also gives \(L_N\to0\) because \(d_{\rm new}=\Theta(\sqrt N)\). We therefore obtain simultaneous logical protection and physical tie saturation at fixed positive noise in a genuinely non-CSS code under a site-dependent full Pauli prior.

## Scope and reproduction

The cyclic HGP has constant encoded dimension and growing distance. The theorem proves the requested \(10n\) identity for an explicit infinite sequence. An extrapolation along the five earlier BB polynomial recipes would require specifying and analyzing its own sequence. Coherent noise, correlated circuit faults, vanishing letter odds outside the separately analyzed X sector, and priors with unbounded spatial contrast lie outside the product-law assumptions here.

Run the finite checks from the repository root. They include complete physical X-triple collision enumeration at \(L=15\), independently of the infinite polynomial argument, constructor checks at \(L=18\), and full inner-block coset and syndrome checks.

~~~bash
PYTHONPATH=src:scripts OPENBLAS_NUM_THREADS=1 \
  ../survey_bp/.venv/bin/python scripts/verify_infinite_pauli_family.py
~~~
