# Code size and the degeneracy channel

[Theory manuscript (PDF)](degeneracy-channel.pdf) · [Editable Typst source](degeneracy-channel.typ) · [Research findings](REPORT.md) · [Definition and proofs](THEORY.md) · [Joint scaling and novelty](JOINT-SCALING.md) · [Infinite HGP and non-CSS Pauli theorems](INFINITE-PAULI-FAMILY.md) · [Surface-code size and ideal logical risk](surface-size-and-risk.png) · [Inverse cutoff across all sizes](inverse-by-size.png)

## Read the plots and tables

| File | How to use it |
|---|---|
| [Full probability surface](coverage.csv) | For a given code and physical X-flip rate, take the largest integer gap whose similarity is at least the requested cutoff. Each row gives cumulative probability through that gap. |
| [Fixed-cutoff data](fixed-cutoff.csv) | Plot physical rate against channel probability for any of the nine example cutoffs. The first column is the requested cutoff. The similarity column gives the lowest lattice value admitted. |
| [Fixed-coverage data](fixed-coverage.csv) | Plot physical rate against the largest similarity cutoff that covers at least the specified fraction. Nine target fractions from 1% to 99% are included. |
| [Ideal logical risk](ideal-logical-error.csv) | Expected failure under maximum-posterior logical-class decoding, with a Monte Carlo standard error where applicable. |
| [Surface](surface-slices.png), [BB](bb-slices.png), [HGP](hgp-slices.png) | Upper panels fix the similarity cutoff. Lower panels fix the required probability. Each dot is a grid value. Vertical segments span the possible estimates from unresolved searches. |
| [Inverse cutoff by size](inverse-by-size.png) | The color gives the tightest ratio covering at least half or nine tenths of draws. Gray cells give both ends of the gap range allowed by the confidence band. White cells lack a run at that rate. |
| [Raw data](raw/) | Exact coset-by-weight spectra or sampled packed physical errors, per-shot integer gap bounds and code manifests. The toric samples also contain four normalized class probabilities and the identity-class probability. |
| [Low-weight census](shells.json) and [patch certificate](patch-certificate.json) | Exact BB/HGP minimum stabilizers and tied input triples. Exact counts of forbidden toric patch syndromes by physical weight. |
| [Verification](verification.json) | Differential comparisons, sample counts and independent physical-space enumerations. |

Use the standard-library lookup for arbitrary cutoffs or coverages at a tabulated rate.

```bash
python scripts/query_size_channel.py toric7 .06 --cutoff .70
python scripts/query_size_channel.py bb144 .06 --coverage .50
```

The code name identifies a construction. For example, `toric7` has distance seven and `hgp7` uses two length-seven classical constituents. Each exact spectrum supports arbitrary physical rates with the formula in the theory note. In the approximate-size tables, each measured rate is a separate population.

## Calculation and uncertainty

The draw is a full IID X-error vector with perfect syndrome. The gap uses the two most probable physical representatives of its actual X stabilizer coset. Independent generators, redundant syndrome coordinates and overall qubit order are handled using the code matrices. The per-code manifest gives their canonical hash. The seed 26112709 together with the code and rate fixes each NumPy generator. Each error appears once in population counts.

**Exact populations.** Form the independent label matrix by stacking paired logical Z rows above independent Z checks. The column for qubit $i$ gives its action on the syndrome/class ID. For every qubit, the weight histogram for ID $c$ receives the previous histogram for $c$ and the previous histogram for $c\oplus c_i$ shifted up one weight. Integer counts sum to the binomial coefficient at every weight and to $2^{\mathrm{rank}(H_X)}$ in each coset. This enumerates the entire distance-four toric distribution, representing $2^{32}$ physical inputs in 131,072 coset histograms. Double precision is used only when evaluating probabilities. The exact tables cover 0.5% to 14% at 0.1 percentage-point spacing.

**Larger periodic surfaces.** Introduce one binary star spin per vertex. XOR the endpoints of each edge to generate the complete star orbit of the injected error. Fix one spin to remove the global duplication. The row transfer computes the minimum and detects multiple minimum paths, as well as summing the product weights. The two boundary twists generate all four logical classes. Factoring the vertical transfer into binary transforms gives $O(d^2 4^d)$ work per draw with $O(2^d)$ working arrays. The ideal-risk observation is $1-\max_C P(C\mid s)$ on each draw. Its reported standard error is the sample standard deviation divided by the square root of the number of draws. The middle similarity step uses a separate zero-input partition sum, exact over the population at each measured rate.

**BB and cyclic HGP.** Two cost bounds help the branch search. Each flip addresses at most three currently unsatisfied Z checks. The stronger bound assigns nonnegative prices to unsatisfied checks, with total price at most one on each available column. Their sum lower-bounds the remaining flips. The search picks a violated parity, branches on the first selected column in that row, and excludes earlier columns for that branch. Logical Z rows enforce coset membership. Search radii follow parity. Greedy star or generator flips supply two distinct candidate representatives and upper bounds on their weights. At a satisfied node, any additional selected bits would form a nonempty stabilizer of weight at least six. Every minimum already has a distinct class neighbor within six. Hence exploring supersets of that node cannot change a decision at any required smaller radius. A node budget leaves a certified interval for the gap. Successive passes intersect the intervals. The input to this search includes the drawn error's class, as required by the definition.

**Low-weight integration.** For the weight-six constructions the identity has gap six and a single flip has gap four. For weight two, the gap is two if the pair lies in any minimum stabilizer and four otherwise. For weight three the exact tied fraction is the number of distinct tied triples divided by the number of triples. All weight-three non-ties have gap two or four. We enumerate the column-label XORs of every triple, using a 64-bit linear projection to sort them, then compare the full labels within every collision group. This recovers every weight-six stabilizer by splitting it into triples. Published finite-rate masses combine the exact binomial probabilities of weights 0, 1, 2, 3 and the residual weight ≥4. At the middle cutoffs any unknown weight-three fraction is estimated from its conditional IID sample, respecting its exact tie fraction. The residual also uses its conditional IID sample. This removes sampling noise for events known from the shell census.

**Reading uncertainty.** The mass endpoints give the certified-in and possible-in estimates with the above weighting. Sampling uncertainty comes in addition. The confidence columns use exact one-sided Clopper–Pearson limits for the definite and possible indicators with a Bonferroni allocation of 0.05 over at most 16 endpoints per code/rate. The resulting band covers all cutoffs simultaneously at that code/rate with at least 95% probability. This guarantee is local to one code and rate. Empty conditional samples contribute their entire possible range. Analytic population bounds supersede sampling where available. Inverse bands use the same confidence envelopes. The error bars on the ideal-risk plot use 1.96 Monte Carlo standard errors.

## Reproduce from the repository root

To rebuild the manuscript with its archived figures, run `typst compile results/degeneracy-size/degeneracy-channel.typ` from the repository root. The PDF was typeset with Typst 0.15.1.

The programs use Python, NumPy, SciPy, Numba, Matplotlib and a C++20 compiler. The run used the environment at `../survey_bp/.venv`. The two shared libraries can be built outside the repository.

```bash
export PYTHONPATH="$PWD/src:$PWD/scripts" OPENBLAS_NUM_THREADS=1
py=../survey_bp/.venv/bin/python
g++ -O3 -std=c++20 -shared -fPIC scripts/toric_class_transfer.cpp -o /tmp/degsize-toric.so
g++ -O3 -std=c++20 -shared -fPIC scripts/class_gap_search.cpp -o /tmp/degsize-pack.so
for c in toric2 toric3 toric4 hgp3; do "$py" scripts/size_channel.py exact "$c"; done
for pair in 'toric5 3072' 'toric6 1536' 'toric7 768' 'toric8 768'; do
  read -r c count <<< "$pair"
  "$py" scripts/size_channel.py surface "$c" --shots "$count" --library /tmp/degsize-toric.so
done
"$py" scripts/size_channel.py surface toric9 --shots 512 --rates .02 .04 .06 .09 .12 --library /tmp/degsize-toric.so
for c in bb72 bb90 bb108 bb144 bb288 hgp7 hgp15; do
  "$py" scripts/size_channel.py bounded "$c" --shots 768 --budget 1000 --library /tmp/degsize-pack.so
  "$py" scripts/size_channel.py refine "$c" --rates .02 .04 .06 --budget 24000 --library /tmp/degsize-pack.so
  "$py" scripts/size_channel.py refine "$c" --rates .02 .04 .06 .09 --budget 12000 --packing --library /tmp/degsize-pack.so
  if [[ "$c" == hgp15 ]]; then
    "$py" scripts/size_channel.py refine "$c" --rates .04 .06 --budget 120000 --packing --library /tmp/degsize-pack.so
  else
    "$py" scripts/size_channel.py refine "$c" --rates .06 --budget 200000 --packing --library /tmp/degsize-pack.so
  fi
  "$py" scripts/size_channel.py refine "$c" --rates .005 .01 .03 .05 .07 .08 .10 .11 .12 .14 --budget 3000 --packing --library /tmp/degsize-pack.so
done
"$py" scripts/size_channel_shells.py bb72 bb90 bb108 bb144 bb288 hgp3 hgp7 hgp15
"$py" scripts/verify_toric_patch.py
"$py" scripts/report_size_channel.py
"$py" scripts/verify_size_channel.py --toric-library /tmp/degsize-toric.so --search-library /tmp/degsize-pack.so
```

In sampled files, `errors` uses NumPy big-bit-order packing along qubits. Slice the unpacked array to the manifest's qubit count. A bounded row's `work` gives the certified minimum weight, or −1 when open, and visits in the most recent search of that row. A toric row's first work column gives its exact minimum weight. The four toric class probabilities are relative to the input class, in order of the two seam twists used by the transfer.
