#set document(title: "Scaling of the degeneracy channel in quantum error correction", description: "Physical posterior gaps and ideal logical error under code-capacity noise.", date: datetime(year: 2026, month: 11, day: 27))
#let ink = rgb("#17303a")
#let accent = rgb("#11695f")
#let muted = rgb("#45616a")
#set page(paper: "a4", margin: (x: 23mm, top: 21mm, bottom: 21mm),
  footer: context [#set text(size: 8.5pt, fill: muted)
    #line(length: 100%, stroke: 0.45pt + rgb("#b3c7c6"))
    #v(1.5mm)
    Physical degeneracy and logical reliability #h(1fr) #counter(page).display()])
#set text(font: "Libertinus Serif", size: 11.8pt, fill: ink, lang: "en")
#set par(justify: false, leading: 0.68em, spacing: 0.83em)
#set heading(numbering: "1.1")
#show heading.where(level: 1): set text(size: 20pt, fill: accent)
#show heading.where(level: 2): set text(size: 13pt, fill: ink)
#show figure.caption: set text(size: 9.5pt, fill: muted)
#set figure(gap: 6pt)
#let result(title, body) = block(width: 100%, fill: rgb("#eff5f3"), stroke: (left: 2pt + accent), inset: (x: 10pt, y: 8pt), radius: 1pt)[*#title* #h(2pt) #body]

#text(size: 10pt, fill: accent, weight: "bold")[QUANTUM ERROR CORRECTION  /  CODE CAPACITY]
#v(2mm)
#text(size: 28pt, weight: "bold")[Scaling of the degeneracy channel in quantum error correction]
#v(1mm)
#text(size: 13pt, fill: muted)[Physical posterior gaps and ideal logical error]
#h(1fr)#text(size: 10pt, fill: muted)[27 November 2026]
#v(3mm)

A decoder can identify the correct logical class with high probability even when several physical corrections in that class have exactly the same posterior. How often does this happen, and how does the answer change with code size? We measure the probability that the runner-up physical correction is at least a specified fraction as likely as the leader in the class of an error drawn from the channel.

On the periodic square surface code, at any fixed positive subthreshold X-flip rate, exact ties become typical while ideal logical error vanishes. When the rate decreases with distance, the two quantities instead follow a tunable trajectory. At $p=c\/d$, the limiting tie probability is $1-exp(-6c^2)$ while logical error still vanishes. For an explicit infinite hypergraph-product family with $n=2 L^2$ qubits and distance $2 L\/3$, the corresponding tie law is $1-exp(-10c^3)$ at $p=c n^(-1\/3)$. We derive a cutoff-dependent extension for independent, site-dependent Pauli noise and evaluate it on a family that admits no CSS representation under local Clifford changes of basis.

#figure(image("surface-size-and-risk.png", width: 100%), caption: [Periodic square surface codes under independent X flips. Each color fixes the physical rate. At 6%, ties rise from 14.27% at distance 3 to an estimated 75.78% at distance 9. Ideal logical error changes from 8.83% to an estimated 2.01%. Section 3 describes the uncertainty.])

#pagebreak()
= What the channel measures

Assume perfect syndrome measurements and identify Pauli words differing only by phase. A physical error $E$ determines a syndrome $s$ and a stabilizer coset $C(E)=E cal(S)$. We call this coset the *drawn logical class*. Its members are precisely the physical corrections that undo the same logical action at that syndrome. Several inequivalent classes can produce $s$.

Order the distinct representatives $e_1,e_2,…$ of $C(E)$ by decreasing probability and define
$ R(C) = P(e_2 bar.v s) / P(e_1 bar.v s), quad
  F_n (p,tau) = Pr (R(C(E)) >= tau), quad 0 < tau <= 1. $
Either conditioning on $C$ or using raw prior probabilities gives the same ratio, since the common normalizer cancels. The outer probability weights each class by the probability that the physical channel draws it. At $tau=1$ the event is an exact tie. Equivalently, a cutoff $tau$ admits log-likelihood gaps through $-ln tau$. Here $p$ denotes a physical noise rate. For site-dependent channels we specify the entire law.

Ideal logical decoding chooses the class with the largest *sum* of representative probabilities. Its block error probability and the inverse degeneracy contour are
$ L_n (p) = 1 - sum_s P(s) max_(C " at " s) P(C bar.v s), quad
  T_n (p,u) = max {tau : F_n (p,tau) >= u}. $
A mass atom can make coverage exceed the target $u$. For a syndrome-based version of $F_n$, use the ratio in a maximum-a-posteriori (MAP) logical class, breaking ties consistently. Coupling that choice and the actual class on the same draw shows that their coverage probabilities differ by at most $L_n$. They agree on every successful logical decision.

== Binary noise makes the cutoff discrete

For independent X flips at rate $0<p<1/2$, let $q=p\/(1-p)$ and let $A_C (j)$ count weight-$j$ representatives of the X stabilizer coset. If $w_1,w_2$ are the first two weights counting distinct representatives, then
$ P(C)=(1-p)^n sum_j A_C (j) q^j, quad R(C)=q^(w_2-w_1). $
For the identity class the unique leader is the identity and the gap is the minimum nonzero stabilizer weight. Other classes can share its zero syndrome. At the opposite endpoint a half-filled even stabilizer gives two equally probable words. Establishing a *leading* tie also requires ruling out a better word.

== One decision, two different posteriors

On the distance-three torus at 6% X noise, Beam pins $E_3=0$ and returns one of two tied physical leaders for syndrome #raw("001800"). The pin retains 55.97% of the original syndrome probability.

#table(columns:(1.6fr,1fr,1.3fr),align:(left,right,right),stroke:none,inset:4pt,
table.hline(),[*Event*],[*Given syndrome*],[*Given syndrome and pin*],table.hline(stroke:0.5pt),
[Exact correction returned],[41.11%],[73.46%],[Its full logical class],[82.92%],[74.38%],table.hline())

The pin removes the other leader and discards a disproportionate share of the returned class. Its representative thus gains posterior mass while its class loses mass. The scaling theory uses the original channel.

#pagebreak()
= Two slices through the probability surface

The triple $(p,tau,F_n (p,tau))$ supports two plots for each code. A horizontal cutoff in posterior similarity gives coverage as the physical rate varies. A fixed population fraction gives the tightest cutoff that still covers it.

#figure(image("surface-slices.png", width: 99%), caption: [Periodic square surface codes. The upper panels hold the similarity cutoff fixed. The lower panels hold the target coverage fixed. Each curve corresponds to one distance. Jumps occur when a discrete likelihood ratio crosses the requested cutoff.])

For a periodic square code of distance $d>=3$, the ratios take values in $ {1,q^2,q^4} $. A star flip changes weight by $4-2j$ when $j$ incident edges are occupied. A unique nonempty minimum has at most one occupied edge at each vertex. Flipping a star at an endpoint then gives a representative two units heavier. All stabilizers have even weight, and the identity class has gap four. It follows that $F_n (p,q^2)=1-P(E in cal(S)_X)$, an exact population identity.

At 6% noise these ratios are 1, 0.00407424 and 0.00001660. A cutoff of 0.01 therefore selects only exact ties. At the fixed numerical cutoff 0.005, all gap-two classes enter as $p$ crosses 6.60%. The transition reflects the change in $q$ as well as the distribution of errors. At 6%, the largest cutoff covering half of the population is $q^2$ at distance 3 and is estimated to be 1 at distance 7.

#pagebreak()
= Finite-size evidence and joint failures

The study covers 16 instances and 163,840 independent error draws, with four complete finite populations as anchors. For the torus, full class weight spectra at distances 2–4 determine the exact population probabilities. At distances 5–9 a transfer calculation finds the exact top-weight multiplicity and evaluates all four binary class masses on each sampled draw. The logical error estimate averages $1-max_C P(C bar.v s)$, avoiding the added variation of a sampled decoder decision.

#figure(table(columns:(1fr,1fr,1fr,1.15fr,1fr), align:(left,right,right,right,right), inset: 5pt, stroke: none,
 table.hline(), [*Distance*], [*Tie mass*], [*Ideal error*], [*Failures in ties*], [*Relative risk*], table.hline(stroke:0.5pt),
 [2],[7.53%],[21.29%],[25.99%],[3.45],
 [3],[14.27%],[8.83%],[61.81%],[4.33],
 [4],[23.43%],[9.96%],[50.21%],[2.14], table.hline()),
 caption: [Complete toric populations at 6% X noise. Write $D$ for a leading tie in the drawn class and $B$ for an ideal logical failure. The last two columns are $Pr(D bar.v B)$ and $Pr(B bar.v D)/Pr(B)$. Maximizing logical classes share uniform tie-breaking probability.])

At distance 3, ties occupy one draw in seven and contain over three fifths of ideal logical failures. Distance 4 illustrates why extrapolating a monotone logical-error trend from adjacent distances is unsafe. At distance 9, 512 draws give a 75.78% tie estimate with a 70.25–80.76% simultaneous cutoff band at that rate. Ideal error is 2.01% with Monte Carlo standard error 0.30 percentage points. The risk bars in the first figure are 1.96 standard errors. Joint failure mass requires the actual class and logical decision together. Multiplying marginal probabilities would miss the enrichment measured in the table.

== What the bicycle measurements establish

The five measured bivariate-bicycle (BB) instances have lengths 72, 90, 108, 144 and 288. An exact census finds $10n$ distinct tied weight-three X inputs in each. At 6% noise their tie estimates rise from 11.09% for BB72 to 37.24–38.15% for BB288. The latter range reflects unresolved gap searches. Including sampling uncertainty gives 32.51–43.08%. For the measured $[[450,32,8]]$ hypergraph-product (HGP) instance the corresponding ranges are 49.61–55.60% and 44.63–60.51%.

The count at weight three and the coverage at 6% answer different questions. Coverage also includes higher-weight inputs. The five BB instances use different polynomial recipes. Section 6 proves their observed triple coefficient for one explicit infinite HGP sequence. Extending those specific BB recipes to a growing-distance family requires a separate construction.

#pagebreak()
= Fixed noise on the square torus

Consider X noise on the periodic $d times d$ square lattice with qubits on its $n=2d^2$ edges, X stars and Z plaquettes. A star acts on the four edges at a vertex, and a plaquette measures parity around a square face. Write $D$ for a leading tie and $B$ for a logical MAP failure. The following statement controls even the rare draws on which logical recovery fails.

#result[Theorem 1.][For every fixed $0<p<1/2$ and $j>0$,
$ 1-F_n (p,1)=o(L_n (p)^j), quad Pr(D bar.v B) -> 1, quad
  frac(Pr(B bar.v D), L_n (p)) -> 1. $
In the subthreshold regime, defined by $L_n (p) -> 0$, the joint trajectory $(L_n,F_n (p,1))$ tends to $(0,1)$.]

*Proof.* The occupied edges of a unique minimum form a matching. Two at one vertex allow a tied star flip, and three or four allow a strict weight reduction. Restrict a matching to the 40 internal edges of an open five-by-five square of vertices. The 16 internal plaquette parities are determined on those edges alone. Enumerating its 2,810,694 matchings leaves eight of the $2^16$ syndrome patterns unattained. One such mask has rows 2, 7, 14, 4, read with the leftmost bit of each row least significant. Each mask is attainable by unrestricted edge errors because the internal face boundaries are linearly independent.

Let $a(p)>0$ be the combined probability of the eight masks. Any one of them forces a tie in every compatible class, independently of the exterior. Disjoint five-by-five patches have independent internal syndromes, so
$ 1-F_n (p,1) <= (1-a(p))^(floor(d/5)^2). $
There is also an entropy proof of the existence of a finite patch. The square-lattice matching entropy per vertex is strictly less than $ln 2$, whereas the logarithm of the number of attainable face masks per vertex tends to $ln 2$ (Friedland and Peled).

Pair every physical error with its translate by a logical of weight $d$. The pair shares a syndrome and has different logical classes. Any decision loses at least the smaller probability in each pair. Summing those minima with $K$ binomial with parameters $d,p$ gives
$ L_n (p) >= Pr(K>d/2) + (1/2)Pr(K=d/2) >= p^d. $
An area-exponential upper bound on uniqueness beats every fixed power of this length-exponential lower bound. Dividing by $L_n$ bounds $Pr(D^c bar.v B)$, and Bayes’ rule gives the last limit. A self-contained sufficient subthreshold interval is $6 sqrt(p(1-p))<1$, obtained by counting nonbacktracking logical paths and bounding their binomial half-tails.

At 6% noise, $a(p)$ is only about $1.18 times 10^(-6)$. The patch explains eventual saturation. The finite-distance populations on the preceding page quantify its onset. Once virtually all draws tie, ties capture almost every failure and their relative risk approaches one.

A separate bound quantifies the ambiguity in identifying the injected word. If a code has $m$ disjoint binary stabilizers of weight at most $w$, their flips generate $2^m$ distinct words from any class leader. Summing their likelihoods gives $max_e P(e bar.v C) <= (1+q^w)^(-m)$. A single physical guess can have vanishing probability even given the correct class. Equality of its two leading probabilities is a stronger property, which on the torus follows from the matching argument.

#pagebreak()
= Decreasing noise and the crossover

Take one binary sector of a Calderbank–Shor–Steane (CSS) code with minimum nonzero X stabilizer weight $w=2h$ fixed, growing X logical distance $d_X$, and bounded degree in the graph connecting qubits that share a Z check. For $1<=r<=h$ define $A_(n,r)$ as the number of distinct $r$-site sets contained in *any* weight-$w$ X stabilizer. Shared subsets contribute once, including when several generators or products generate the same witness.

#result[Theorem 2.][Suppose $A_(n,r)$ grows linearly in $n$ and $p=p_n -> 0$ with $A_(n,r) p^r -> lambda < infinity$. For $q=p\/(1-p)$,
$ (L_n (p),F_n (p,q^(w-2r))) -> (0,1-exp(-lambda)). $
The case $r=h$ gives exact ties. Smaller $r$ gives near-tie cutoffs with distinct onset scales.]

*Proof.* A zero-syndrome support splits into connected zero-syndrome components. For large $n$ every component has size at least $w$ and each of size $w$ belongs to the stabilizer. There are at most $n K^ell$ connected supports of size $ell$ for a constant $K$ determined by the degree. A size-$w$ component that lowers the draw’s weight needs at least $h+1$ faults. A size-$(w+j)$ component that increases it by at most $w-2r$ needs at least $r+ceil(j/2)$ faults. A union bound, summed over $j>=1$, puts the total exceptional probability at $O(n p^(r+1))=o(1)$.

Outside that event the draw minimizes weight in its class. A rival has gap at most $w-2r$ exactly when some counted $r$-set is occupied. The sum of these indicator means is $A_(n,r)p^r$. Each indicator overlaps boundedly many others and a distinct overlapping pair requires at least $r+1$ faults. The dependency-neighborhood Poisson bound of Arratia, Goldstein and Gordon therefore gives zero-count probability $exp(-A_(n,r)p^r)+o(1)$.

A minimum-weight decision that fails has a logical residual component of length at least $d_X$ with at least half its sites in error. Its risk, and hence ideal risk, is at most $n z^(d_X)/(1-z)$ for $z=2K sqrt(p(1-p))<1$. This tends to zero on the stated scale.

== A contour one can compute

The distinction between planting a half and certifying a leader is visible on the torus. For $d>=5$, summing the stars immediately east and west of a vertex occupies half its central star. The resulting error belongs to the identity class, whose unique leader has weight zero. The exceptional-event bound in Theorem 2 explains when such examples can be neglected.

On the square torus six occupied pairs per star give $A_(n,2)=6d^2$. With $p=c\/d$, the tie probability tends to $1-exp(-6c^2)$. Setting it to one half gives $p tilde.op sqrt((ln 2)/6)/d approx 0.33989/d$. At the smaller scale $p=c/(2d^2)$ the $q^2$ cutoff already covers a limiting fraction $1-exp(-c)$. At $d=10^4$, $p=0.34/d$, explicit overlap and longer-cycle bounds put tie mass between 49.9507% and 50.0946%. This interval comes from inequalities evaluated at that distance.

#pagebreak()
= A growing-distance family with $A_(n,3)=10n$

For each multiple $L$ of three with $L>=15$, form the HGP of the length-$L$ cyclic check $1+x+x^2$ with itself (Tillich and Zémor). A classical codeword obeys $v_(i+2)=v_i+v_(i+1)$ over $bb(F)_2$. Its two initial bits determine the word, and every nonzero word repeats a period of three with two ones.

#result[Theorem 3.][This family has parameters $[[2L^2,8,2L\/3]]$. Its minimum X stabilizers have weight six and $A_(n,3)=20L^2=10n$ exactly. Hence at $p=c n^(-1\/3)$ the limiting pair of ideal logical error and exact-tie probability is $(0,1-exp(-10c^3))$.]

*Dimension and distance.* In the periodic polynomial ring in $x,y$ of period $L$ on both axes, put $a=1+x+x^2$ and $b=1+y+y^2$. X stabilizers are $(a f,b f)$. Z stabilizers are shifts of the reversed pair $(overline(b),overline(a))$. The two maps have rank $L^2-4$ each, since the two single-axis kernels have dimension two and their tensor product is their joint kernel. A normalizer word commutes with all checks. It acts logically if it lies outside the stabilizer. A pure X normalizer $(u,v)$ satisfies $b u=a v$. If $u$ has nonzero image modulo $a$, contracting along $x$ produces a nonzero classical word in the $y$ kernel of $b$. Hence at least $2L\/3$ rows are occupied. The same argument applies to $v$ modulo $b$. If both images vanish, write $u=a f_0$. Then $v+b f_0$ is in the intersection of the $x$ kernel of $a$ and the $y$ image of $b$. By tensor factorization it equals $b f_1$ with $a f_1=0$. Thus the word is a stabilizer. A single column supporting a nonzero classical $y$ word in $u$, with $v=0$, attains the bound. Reflection and block exchange give the Z distance.

*Classification of small supports.* A nonzero X normalizer of weight at most six misses two consecutive coordinates on each cyclic axis because $L>12$. Cut the axes there, so $b u=a v$ holds for ordinary polynomials. Coprimality gives $(u,v)=(a f,b f)$. Let $s,j$ count nonempty rows and columns of $f$. Each corresponding row of $a f$ and column of $b f$ contains at least two terms, since neither polynomial divides a monomial. Thus $2(s+j)<=6$. If $(s,j)=(1,2)$, the two columns of $b f$ already contribute six sites and $a f$ is nonempty. The transposed case is identical. Only a monomial $f$ remains. The reflected argument classifies Z words. An X row and a Z row meet on at most two sites, which rules out coincident weight-six supports for a mixed minimum.

*Counting inputs.* Two distinct X rows share at most two sites. All twenty triples per row are consequently distinct across the $L^2$ rows. Theorem 2 gives the cubic law. At target coverage $u$ the physical rate is asymptotic to $(-ln(1-u)/(10n))^(1/3)$. This sequence and the measured BB instances share the triple coefficient, while their pair counts differ ($13n\/2$ and $15n\/2$, respectively).

#pagebreak()
= A cutoff law for independent Pauli noise

For each site $i$ and Pauli letter $a in {X,Y,Z}$, set $frac(P_i (a), P_i (I))=t rho_(i,a)$ with fixed bounds $0<m<=rho_(i,a)<=M$. Allow the factors to vary across sites and block lengths. A word $v$ has likelihood proportional to $t^(|v|) b(v)$, where $b(v)$ is the product of its nonidentity letter factors. The scale $t$ measures odds. Writing $s_i=sum_a rho_(i,a)$, the total fault probability at site $i$ is $(t s_i)/(1+t s_i)$.

Assume bounded degree in the graph joining sites that share a stabilizer generator, growing quantum distance and fixed minimum stabilizer weight $w>=2$. Put $h=ceil(w/2)$. For each Pauli-labeled input $alpha$ of weight $h$, form the local alternatives
$ cal(V)(alpha) = {v in alpha cal(S) : |v| <= h}. $
If this set has at least two words, sort their actual scores $t^(|v|) b(v)$ and call the second-to-first ratio $m_t (alpha)$. Otherwise omit the input. In the exponent below each qualifying *input* contributes once, weighted by its own probability factor.

#result[Theorem 4.][At $t=c n^(-1\/h)$, for fixed $c>0$ and $0<tau<=1$, let
$ Lambda_n (tau) = t^h sum_(alpha: m_t (alpha)>=tau) b(alpha). $
Then $Pr(R>=tau)=1-exp(-Lambda_n (tau))+o(1)$ and $L_n=o(1)$. The exponent may depend on $n$. A limit follows whenever it converges.]

*Why a local score gives the global gap.* A stabilizer carrying one of these words to another has weight between $w$ and $2h$. It touches all occupied sites of the input. An identical retained letter would leave support at most $2h-2<w$. Such a stabilizer is connected, since two nonempty normalizer components would together require at least $2w$ sites for sufficiently large $n$. Hence there are $O(n)$ candidates of bounded spatial extent.

For a connected phase-free Pauli normalizer $G$ of size $ell$, define $Q_G=P(E G)/P(E)$. Independence and Markov’s inequality give, for $v>0$,
$ Pr(Q_G >= v) <= v^(-1/2) product_(i in op("supp")(G)) sum_a sqrt(P_i (a)P_i (a G_i))
  <= v^(-1/2)(C sqrt(t))^ell. $
The two terms pairing the identity with a nonidentity letter cost order $sqrt(t)$ per site. Counting connected labeled supports by $n K^ell$ makes the total contribution at $v=tau$ from lengths greater than $2h$ of order $n t^(h+1/2)=o(1)$. For shorter supports, more than $h$ faults cost $O(n t^(h+1))$. Fewer than $h$ give an unfavorable extra power of $t$. The remaining competitive components are exactly the local orbits above.

#pagebreak()
== From local alternatives to the global posterior

Distinct nearby weight-$h$ inputs that can co-occur require at least $h+1$ faults. Away from this event the competitive neighborhoods are disjoint. Choosing each local best word attains the global optimum. A rival can attain a fraction $tau$ of the optimum precisely when one local runner-up attains it. Indeed, every stabilizer difference decomposes into disjoint components. A component with ratio below $tau$ relative to the draw stays below cutoff after normalization by the product of attainable local maxima. This reasoning includes cases in which the draw itself loses locally.

A marked input occurs with probability $t^h b(alpha)(1+O(t))$. Summing joint probabilities for distinct overlapping eligible inputs costs $O(n t^(h+1))$. The dependency-neighborhood Poisson bound gives the exponent in Theorem 4. A wrong-class maximum-likelihood physical decision must have a logical component of length at least the distance with $Q_G>=1$. The same connected-support estimate at $v=1$ bounds ideal logical risk by $n (K C sqrt(t))^d/(1-K C sqrt(t))=o(1)$. This completes the proof.

For smaller cutoffs, fix $1<=r<w/2$, $t=c n^(-1\/r)$ and $tau=T t^(w-2r)$ with $T>0$. Count each distinct labeled $r$-subword $alpha$ of a weight-$w$ stabilizer once if some extending stabilizer $G$ has $b(alpha G)/b(alpha)>=T$. Its exponent contribution is $t^r b(alpha)$. All $r$ occupied letters must match $G$ to reach the cutoff. A mismatch costs another power of $t$. The same likelihood bound summed over longer components is $O(n t^(r+1/2))$. This recovers the moving-cutoff hierarchy with unequal odds.

= Two evaluations on the cyclic HGP

Under homogeneous Pauli noise with total rate $p=c n^(-1\/3)$, let $a_X,a_Y,a_Z$ be the probabilities of the respective letters given a fault. Each matched X or Z triple has an equally probable complement. Minimum generators contain only X or only Z. The limiting tie exponent is $10(a_X^3+a_Z^3)c^3$. Thus it is $20c^3\/27$ under depolarizing noise, compared with $10c^3$ under binary X noise.

Apply a phase gate to each right-block qubit. The X checks acquire three X and three Y letters. Choose left-block odds $(rho_X,rho_Y,rho_Z)=(2,1,1)$ and right-block odds $(3,1,2)$. For each minimum generator, exactly three matched letters have factor two. Selecting $j$ of the enhanced letters has multiplicity $binom(3,j)^2$, weight factor $2^j$ and similarity $2^(-abs(2j-3))$. At $t=c n^(-1\/3)$, coverage tends to $1-exp(-kappa_tau c^3)$ with
$ kappa_tau = cases(0 & quad "if" quad 1/2 < tau <= 1, 54 & quad "if" quad 1/8 < tau <= 1/2, 63 & quad "if" quad 0 < tau <= 1/8). $
The exact-tie probability vanishes on this scale, yet a factor-of-two cutoff already has positive limiting coverage.

#pagebreak()
= An intrinsically non-CSS example

Encode each of the $n=2L^2$ outer HGP qubits in an eleven-qubit shortened dodecacode block. The resulting family has $N=11n$, eight logical qubits and distance between $5(2L\/3)$ and $11(2L\/3)$. To specify the inner block, take the twelve-vertex circulant graph with neighbor offsets $plus.minus 1,plus.minus 3,6$ and adjacency matrix $Gamma$. In its graph stabilizer $(x,Gamma x)$ require both bits on vertex 11 to vanish and delete that vertex (numbering from zero). The ten independent generators yield the stabilizer weight enumerator
$ 1+198z^6+495z^8+330z^10. $
Complete enumeration of the 4,096 normalizer words gives logical distance five. Any concatenated normalizer induces a normalizer on the outer blocks. A nonzero induced pattern requires at least six nontrivial blocks, costing at least five sites each. Hence every weight-six stabilizer lies in a single block. A logical outer pattern requires at least $2L\/3$ blocks, proving the distance bound. The upper bound follows by lifting an outer minimum logical. Generator weights and degrees remain bounded.

A local Clifford change to CSS form would require the inner Z checks to distinguish $1+11+binom(11,2)=67$ binary X errors of weight at most two, since no two differ by a nonidentity normalizer of weight at most four. This takes at least seven independent Z checks. The symmetric X requirement brings the total to at least fourteen, exceeding the rank ten. In the concatenation the stabilizer subgroup supported on one block equals its inner stabilizer. A CSS group restricted to operators on a fixed support remains CSS by taking the X and Z parts separately. Thus the obstruction survives concatenation and single-qubit Clifford changes of basis.

#figure(table(columns:(1.65fr,1fr,1fr), align:(left,right,right), stroke:none,inset:5pt,
 table.hline(),[*Triple leaders in class*],[*Classes*],[*Drawn triples*],table.hline(stroke:0.5pt),
 [1],[1,251],[1,251],[2],[1,224],[2,448],[3],[252],[756],table.hline()),
 caption:[Complete stabilizer-coset census of the $binom(11,3) 3^3=4,455$ Pauli-labeled triples in one inner block. Each triple is a leader under depolarizing noise, since a lighter rival would differ on fewer than six sites.])

There are 3,204 tied inputs per block. For depolarizing noise each specific triple has leading probability $(p/3)^3$. At total rate $p=c N^(-1\/3)$ this gives
$ (L_N,Pr(R=1)) -> (0, 1-exp(-(356/33)c^3)), quad 356/33=3204/(11 dot 27). $
Simply counting complementary halves of the 198 generators would count some inputs twice. Grouping by the entire stabilizer coset is essential for this coefficient.

#pagebreak()
= Which conclusions survive a change of prior?

On the same non-CSS family, repeat the odds triples $(2,1,1)$, $(1,2,1)$, $(1,1,3)$, $(2,1,2)$ and $(1,1,1)$ cyclically across the eleven sites of each inner block. Sorting each local orbit by its actual scores gives the following exact coefficients. In all three columns the ideal logical error tends to zero.

#figure(table(columns:(1.7fr,1fr,1fr,1fr),align:(left,center,center,center),stroke:none,inset:6pt,
 table.hline(),[*Similarity cutoff $tau$*],[1],[$1/2$],[$1/4$],table.hline(stroke:0.5pt),
 [*Coefficient $kappa_tau$*],[$1231/11$],[$5295/11$],[$7264/11$],table.hline()),
 caption:[Coverage tends to $1-exp(-kappa_tau c^3)$ at odds scale $t=c N^(-1\/3)$. The mean total fault probability is $(46/11)t+O(t^2)$. To use mean physical rate as the horizontal axis, multiply these coefficients by $(11/46)^3$.])

There is also a fixed-positive-noise result. The 4,096 inner cosets fall into 1,024 syndromes with four classes each. Under depolarizing noise, 108 syndromes force ties in *all four* classes throughout $0<p<3/4$. Under a second prior, doubling only the X odds on the first site and setting all other factors to one, 30 syndromes do so throughout $0<t<1/2$. In each case the ordering follows from weights and the finite letter factors. The preceding five-triple prior has no such all-class forcing syndrome in the small-$t$ enumeration.

For either forcing law let $a>0$ be the chance of a forcing inner syndrome. A global leader must maximize within its chosen class on each block. One forcing syndrome thus suffices for a global tie, and independence gives $1-F_N<= (1-a)^(N/11)$ at exact-tie cutoff. Pairing by a physical logical of length $O(sqrt(N))$ lower-bounds logical risk by $m_p^(O(sqrt(N)))$, where $m_p>0$ is the smallest site-letter probability including the identity. The area-versus-length argument of Theorem 1 applies again. At sufficiently small fixed noise the connected-support upper bound also drives logical risk to zero.

== What the theory leaves open

The size-dependent quantity developed here is the physical-error-weighted coverage of a posterior-gap cutoff. Finite-size enrichment, fixed-noise saturation and the dilute crossover describe different operating regimes. A logical decoder can succeed throughout much of each regime. Establishing a causal link to belief-propagation failure requires measuring decoder outcomes at fixed rate and gap, since a uniquely identified logical class can still contain many tied representatives.

Open questions include fixed-noise saturation for the unmodified cyclic HGP, an infinite extension of the five measured BB recipes, and sharp finite-size corrections to the Poisson contours. For continuously varying priors the behavior as the cutoff approaches one requires specifying how fast that cutoff moves. Correlated circuit faults introduce a different sample space and likelihood law. Its crossover exponent remains open.

#pagebreak()
= Sources and reproducibility

== Relation to prior work

The distinction between an individual physical error and the summed probability of its logical class is standard in quantum decoding. Dennis and colleagues connect topological recovery to a statistical-mechanical model. Stace and Barrett account for path degeneracy in surface-code decoding. Hammar and colleagues count low-weight representatives by equivalence class, and Wichette and colleagues study their multiplicities through partition functions. The specific quantities analyzed here are the sampled-class top-two ratio, its cutoff coverage and its joint scaling with logical risk. Historical priority for these formulations is open.

#let ref(auth, desc, url, tag) = block(above: 3pt, below: 3pt)[*#auth* #desc #link(url)[#text(fill:accent)[#tag]]]
#ref([Calderbank, Rains, Shor and Sloane.], [Quantum error correction via codes over GF(4).], "https://arxiv.org/abs/quant-ph/9608006", [quant-ph/9608006])
#ref([Dennis, Kitaev, Landahl and Preskill.], [Topological quantum memory.], "https://arxiv.org/abs/quant-ph/0110143", [quant-ph/0110143])
#ref([Stace and Barrett.], [Error correction and degeneracy in surface codes suffering loss.], "https://arxiv.org/abs/0912.1159", [0912.1159])
#ref([Hammar et al.], [Error-rate-agnostic decoding of topological stabilizer codes.], "https://arxiv.org/abs/2112.01977", [2112.01977])
#ref([Wichette et al.], [A partition function framework for estimating logical error curves in stabilizer codes.], "https://arxiv.org/abs/2505.15758", [2505.15758])
#ref([Tillich and Zémor.], [Quantum LDPC codes with positive rate and minimum distance proportional to $n^(1/2)$.], "https://arxiv.org/abs/0903.0566", [0903.0566])
#ref([Kovalev and Pryadko.], [Fault-tolerance of “bad” quantum low-density parity check codes.], "https://arxiv.org/abs/1208.2317", [1208.2317])
#ref([Friedland and Peled.], [Theory of computation of multidimensional entropy with an application to the monomer–dimer problem.], "https://arxiv.org/abs/math/0402009", [math/0402009])
#ref([Arratia, Goldstein and Gordon.], [Two moments suffice for Poisson approximations.], "https://doi.org/10.1214/aop/1176991491", [Ann. Probab. 17 (1989)])

== Evidence behind the numerical constants

The accompanying repository directory #raw("results/degeneracy-size/") contains the figures and machine-readable data. #raw("coverage.csv") contains every attainable gap step at each tabulated code and rate. #raw("toric-joint-exact.csv") records joint failure probabilities. #raw("patch-certificate.json") stores the forbidden masks and exact weight counts. The support and Pauli censuses are in #raw("shells.json") and #raw("infinite-pauli-checks.json"). The latter includes the independent check of all 15,086,400 binary triples at $L=15$ and the complete inner-block coset counts. #raw("toric-dilute-bounds.csv") gives the certified finite-size intervals.

The directory README describes the raw samples, seeds, confidence bands and code constructors. The proof notes and verification programs accompany the data. The Beam example comes from syndrome #raw("001800") in the toric 6% archive under #raw("results/controller-mechanisms/"). The figures and numerical examples use the archived calculations through repository revision #raw("dfdda43").
