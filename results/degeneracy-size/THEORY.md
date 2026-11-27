# Physical degeneracy in the drawn logical class

The [joint scaling theorems](JOINT-SCALING.md) give a fixed-noise failure-conditioning bound and a dilute Poisson law for the cutoff contours, with a novelty comparison and theory roadmap.

## The probability surface

Take one CSS sector under independent X flips of probability $0<p<1/2$ and perfect syndrome measurements. Write $S_X$ for the binary row space of the X stabilizers. The draw $E$ determines the coset $C=E+S_X$. Its syndrome and logical label together specify $C$. Let $w_1(C),w_2(C)$ be the two smallest weights of **distinct vectors**, counting multiplicity. With $q=p/(1-p)$, their syndrome-conditioned posterior ratio is $R=q^{g(C)}$ where $g=w_2-w_1$. Conditioning further on the logical class leaves this ratio unchanged.

The channel probability at inclusive cutoff $t$ is

$$F_n(p,t)=\Pr_p[R(E+S_X)\ge t]=\sum_C {\bf1}\{q^{g(C)}\ge t\}(1-p)^n\sum_w A_C(w)q^w.$$

Here $A_C(w)$ counts weight-$w$ vectors in $C$. The sum weights each class by its physical occurrence probability, including all its representatives. This is an evaluation statistic of the actual error class. A syndrome-only version would require a rule to aggregate over the compatible classes. The fixed-coverage curve is $T_n(p,u)=\max\{t\in[0,1]:F_n(p,t)\ge u\}$ for $0<u\le1$. An atom can make the attained mass larger than $u$.

The ideal logical block error is $1-\sum_s\max_{C:s(C)=s}\Pr_p(C)$. It depends on sums over representatives. The random-bond Ising correspondence relates a toric coset mass to a partition function and its minimum representatives to ground states modulo a global spin flip. The ground-state multiplicity and the finite-temperature class probability answer different questions. Both have precedents in the physics and decoding literature. The size-dependent probability and inverse-cutoff curves here use the distribution of the drawn class. Priority for this presentation remains open. [Dennis et al.](https://arxiv.org/abs/quant-ph/0110143) · [Bravyi, Suchara and Vargo](https://arxiv.org/abs/1405.4883) · [Ground states of the two-dimensional random-bond Ising model](https://www.jstage.jst.go.jp/article/jpsj1946/59/10/59_10_3531/_article/-char/en)

## Three possible similarities on the periodic square surface code

For the repository's $[[2d^2,2,d]]$ code, every X stabilizer is a cut of the primal graph. The minimum nonempty cut has four edges. Flipping a star touching $j$ occupied edges changes the weight by $4-2j$. A minimum has $j\le2$ at every vertex. A unique minimum has $j\le1$ everywhere, so its occupied edges form a matching.

A unique nonempty minimum has an occupied edge. Flipping a star at either endpoint adds exactly two to its weight. All cuts have even size, so two is the exact next gap. The identity coset has gap four. Tied minima have gap zero. Consequently the full distribution has support $\{1,q^2,q^4\}$. In particular,

$$F_n(p,q^2)=1-\Pr_p(E\in S_X),\qquad F_n(p,q^4)=1.$$

This gives an exact population value for the middle step even at distances where exact-tie prevalence is sampled. The identity coset includes positive-weight stabilizer errors. Zero syndrome also admits nontrivial logical classes.

## Low noise at fixed distance

For $d\ge3$, every weight-four X stabilizer on this torus is a star. To see this, count horizontal and vertical transitions in the indicator of one side of the cut. Each mixed row or column costs at least two transitions. If there are transitions in only one direction there are at least $2d$. Four transitions therefore require exactly one mixed row and one mixed column. Away from their intersection the indicator is constant, and the exceptional vertex or its complement defines a star.

A weight-two input has tied leaders precisely when its two edges lie on a star. No two distinct stars share two edges at $d\ge3$, so exactly $6d^2$ weight-two inputs qualify. No lighter input qualifies. Thus

$$F_{2d^2}(p,1)=6d^2p^2+O_d(p^3).$$

The distance-two multigraph has 28 qualifying pairs by complete enumeration. The expansion is for each fixed size. Using the first term as a probability estimate at large $d$ can give a value above one.

For the five BB and three cyclic HGP instances studied here, all X generators have weight six. Full coset labels of errors through weight two are distinct, excluding stabilizers of weights two and four. Parity excludes odd stabilizers. A weight-three error is therefore minimum in its own class. It ties precisely when another triple has the same full label. If $a_3$ counts such **input triples**, then

$$F_n(p,1)=a_3p^3+O_n(p^4).$$

Enumerating every triple gives $a_3=10n$ for all five BB instances and for HGP lengths 98 and 450. The small HGP length 18 has $a_3=276$. Several minimum stabilizers can share a triple there, so merely multiplying the number of generators by 20 would give an incorrect coefficient. At fixed small nonzero $p$, the contribution of weight three is exactly $a_3p^3(1-p)^{n-3}$, and all remaining contributions are bounded by $\Pr[\mathrm{Bin}(n,p)\ge4]$. [Complete shell counts](shells.json)

## At fixed positive noise the toric exact-tie probability tends to one

Consider an open patch of five by five vertices, containing 40 edges and 16 full plaquettes. The restrictive property above gives a local certificate. If the 16 plaquette parities cannot arise from a matching of the internal edges, every compatible global minimum has a vertex with two occupied internal edges. Flipping its star produces another minimum in the same class, for every logical class compatible with that syndrome.

For example, read the following parity pattern in rows with the first column as the least significant bit.

```text
0 1 0 0
1 1 1 0
0 1 1 1
0 0 1 0
```

One direct proof tracks the last row's horizontal matching $h$ and outgoing vertical edges $v$. Given the next syndrome row $b$, the next horizontal mask is determined by the plaquette equation $h'=b\oplus h\oplus((v\oplus(v\!>\!>1))\mathbin{\&}15)$. Retain states with disjoint occupied vertices and branch over every allowed outgoing vertical subset. The numbers of feasible states start at 70 and fall to 53, 29, 13 and **zero**. Allowing external edges cannot create an internal matching with these parities. A second calculation recursively enumerated all **2,810,694** matchings by choosing the partner of the first free vertex or leaving it unmatched. Exactly **eight** of the 65,536 parity patterns are impossible. [Row verifier](../../scripts/toric_forbidden_patch.py) · [Independent matching enumeration](../../scripts/verify_toric_patch.py)

Let $a(p)$ be the probability of any of the eight forbidden patterns on one patch. An independent integer count over all $2^{40}$ error assignments, grouped by syndrome and weight, gives $a(p)>0$ for every $0<p<1/2$. Its first nonzero count is 96 assignments of weight six. A $d\times d$ torus contains at least $\lfloor d/5\rfloor^2$ vertex-disjoint patches, whose internal physical errors are independent. Hence

$$F_{2d^2}(p,1)\ \ge\ 1-(1-a(p))^{\lfloor d/5\rfloor^2}\ \longrightarrow\ 1.$$

This proves the same limit for every lower similarity cutoff, and $T_n(p,u)=1$ eventually for any fixed $u<1$. The bound establishes the limit and can be very loose at working sizes. At $p=0.06$, $a(p)=1.18425\times10^{-6}$, whereas size nine already shows ties in roughly three quarters of draws. Many ordinary ties do not require the strong local obstruction used in the proof. The limit entails no ordering theorem for consecutive finite distances. [Integer counts and patch probabilities](patch-certificate.json)

Allow a one-vertex gap between neighboring patches and use $\lfloor d/6\rfloor^2$ of them. Each forbidden patch gives a flippable star in every fixed minimum. The chosen stars have disjoint edge supports, so each subset produces a distinct equal-weight representative. Conditional on $J$ forbidden patches, the minimum multiplicity is at least $2^J$, where $J$ has the binomial law for those independent patches.

## Simultaneous logical protection

A simple counting argument gives a regime where the two limiting statements can be proved together. A minimum-weight syndrome correction that fails logically differs from the actual error on a noncontractible cycle of length $\ell\ge d$ in the dual graph. The cycle can be taken simple by decomposing the residual even subgraph. Flipping that cycle cannot improve the chosen minimum, so the actual error occupies at least half its edges. For a given cycle the binomial tail is at most $(2\sqrt{p(1-p)})^\ell$. There are at most $4d^2 3^{\ell-1}$ candidate walks of length $\ell$. If $6\sqrt{p(1-p)}<1$, summing over $\ell\ge d$ gives vanishing failure probability. The ideal logical decoder does at least as well.

Thus for every fixed $0<p<(1-\sqrt{8/9})/2\approx0.0286$, the ideal logical block error tends to zero while the probability of a same-class physical tie tends to one. This elementary sufficient noise range is conservative. The measurements at 4%, 6% and 9% examine finite sizes beyond that bound. [Topological quantum memory and its cycle-counting argument](https://arxiv.org/abs/quant-ph/0110143)
