# Diagnostic metrics reference

This document summarizes the metrics used in the adversarial half-stabilizer experiments. The main target is the **full degeneracy support**: the flipped half of an even-weight stabilizer union its complementary half.

The most important distinction is:

- **Raw diagnostics** are computed from BP beliefs, messages, hard decisions, and the observed syndrome. They do **not** require knowing the injected error or stabilizer support and can therefore be used by a decoder.
- **Evaluation metrics** such as support AUROC and precision compare a diagnostic with the known planted support. They require ground truth and are used only to measure diagnostic quality.

No scalar diagnostic was code-invariant in the experiments. Direction, observation window, decoder factorization, stabilizer geometry, and even the chosen half-split can change which metric is informative.

## Notation

For qubit or variable \(i\) at iteration \(t\):

- \(L_i^{(t)}\) is the binary posterior log-likelihood ratio (LLR), with positive values favoring no error:
  \[
  L_i^{(t)}=\log\frac{P(e_i=0)}{P(e_i=1)}.
  \]
- \(q_i^{(t)}=P(e_i=1)=1/(1+e^{L_i^{(t)}})\).
- \(T\) is the complete iteration count and \(W\) is the selected final-window width.
- \(\mathcal T_W=\{T-W+1,\ldots,T\}\) is the diagnostic tail.
- \(S\) is the known full stabilizer support, used only for evaluation.

For BP4, the four posterior states are ordered \(I,X,Z,Y\). Scalar diagnostics are applied after one of the projections described below.

## 1. Direct marginal-trace metrics

These per-qubit metrics are computed from the selected tail \(\mathcal T_W\).

| Metric | Formula | Intended signal | Needs planted support? |
|---|---|---|---|
| Absolute time mean | \(A_i=|\frac1W\sum_{t\in\mathcal T_W}L_i^{(t)}|\) | Low values indicate time-averaged ambiguity or cancellation | No |
| Mean absolute marginal | \(M_i=\frac1W\sum_{t\in\mathcal T_W}|L_i^{(t)}|\) | Magnitude remains high when confident positive/negative oscillations cancel in \(A_i\) | No |
| RMS deviation | \(R_i=\sqrt{\frac1W\sum_t(L_i^{(t)}-\bar L_i)^2}\) | High values indicate oscillation around the temporal mean | No |
| Maximum deviation | \(D_i^{\max}=\max_t|L_i^{(t)}-\bar L_i|\) | Largest tail excursion | No |
| Sign-flip count | \(F_i=\sum_t\mathbf1[\operatorname{sgn}L_i^{(t)}\ne\operatorname{sgn}L_i^{(t-1)}]\) | High values indicate hard posterior alternation | No |
| Sign-flip rate | Sign-flip count divided by \(W-1\) | Window-normalized sign instability | No |
| Period-two amplitude | \(P_i^{(2)}=\frac12|\operatorname{mean}_{t\,\mathrm{even}}L_i^{(t)}-\operatorname{mean}_{t\,\mathrm{odd}}L_i^{(t)}|\) | High values identify a two-cycle | No |
| Lag-two RMS residual | \(D_i^{(2)}=\sqrt{\operatorname{mean}_t(L_i^{(t)}-L_i^{(t-2)})^2}\) | Low values indicate a clean period-two orbit | No |
| Lag-two mean-absolute residual | \(\operatorname{mean}_t|L_i^{(t)}-L_i^{(t-2)}|\) | Alternate scalar summary of period-two consistency | No |

The project uses the **RMS** lag-two residual in the six-component diagnostic vector. The older scalar trace summary records the **mean-absolute** lag-two residual; these are related but not identical.

### Absolute value of the average versus average of absolute values

The project records both orders of operation:

\[
\left|\frac1W\sum_t L_i^{(t)}\right|
\qquad\text{and}\qquad
\frac1W\sum_t|L_i^{(t)}|.
\]

They answer different questions. The first becomes small under sign cancellation. The second remains large if the decoder is confident at each iteration but alternates between signs. Their difference is therefore itself informative about oscillatory ambiguity.

### Support-level aggregates

For the flipped half, complementary half, and their union, the report aggregates the per-qubit quantities as:

- mean and sum of \(|\bar L_i|\);
- mean and sum of \(\overline{|L_i|}\);
- root-mean-square of the per-qubit RMS deviations;
- maximum absolute deviation over the support;
- mean sign-flip count;
- mean period-two amplitude;
- mean lag-two residual.

These support aggregates require the candidate support and are descriptive/evaluative; the underlying per-qubit vectors do not.

## 2. BP4 scalar projections

BP4 produces a four-state posterior, so a scalar projection must be chosen before applying the trace metrics.

### Stabilizer-local contrast

For the local Pauli \(S_i\) of the selected stabilizer,

\[
C_i^{(t)}=\log P_i^{(t)}(I)-\log P_i^{(t)}(S_i).
\]

This is the report's **BP4 contrast**. It asks whether identity or the specific stabilizer Pauli is preferred. It depends on knowing which stabilizer is being diagnosed, but it does not require knowing which half was injected.

### Identity-versus-any-error LLR

\[
L_{i,\mathrm{any}}^{(t)}=\log P_i^{(t)}(I)-\log\left(P_i^{(t)}(X)+P_i^{(t)}(Z)+P_i^{(t)}(Y)\right).
\]

This projection is stabilizer-independent and measures identity against any Pauli error.

### CSS-sector LLR

The literature campaign compares BP4 with binary X-sector BP using

\[
L_{i,X}^{(t)}=\log(P(I)+P(Z))-\log(P(X)+P(Y)).
\]

For the Z sector,

\[
L_{i,Z}^{(t)}=\log(P(I)+P(X))-\log(P(Z)+P(Y)).
\]

The six literature diagnostics use this CSS-sector projection for BP4. Message-level BP4 scores are explicitly adaptations, because the original papers do not all define a quaternary form.

### Pauli entropy

\[
H_i^{(t)}=-\sum_{a\in\{I,X,Z,Y\}}P_i^{(t)}(a)\log P_i^{(t)}(a).
\]

High entropy means the four-state posterior is uncertain. Entropy was recorded as a descriptive BP4 marginal diagnostic rather than the primary support-ranking score.

## 3. Literature-derived dynamics diagnostics

The following six scores were evaluated exhaustively and later used as alternative beam-search branch selectors.

| Diagnostic | Implemented definition | Support/branch direction | Source |
|---|---|---|---|
| Signed LLR accumulation | \(R_i=|\sum_{t=1}^{T}L_i^{(t)}|\) | **Low**: branch on the smallest value | [Beam Search Decoder](https://arxiv.org/html/2512.07057v2) |
| Mean probability variation | \(V_i=\operatorname{mean}_{t\in\text{final 20\%}}|q_i^{(t)}-q_i^{(t-1)}|\) | **High** | [BP–Tesseract](https://arxiv.org/html/2609.10056v1) |
| Uncertainty × instability | \(U_i=\min(q_i^{(T)},1-q_i^{(T)})V_i\) | **High** | [BP–Tesseract](https://arxiv.org/html/2609.10056v1) |
| Composite rewinding score | \(M_i=(0.5\tilde U_i+0.3\tilde E_i+0.2\tilde O_i)/(\tilde D_i+10^{-12})\) | **High** | [Multistage Rewinding](https://arxiv.org/html/2608.07783v1) |
| Message sign changes | Mean incident-edge count of variable-to-check message sign reversals | **High** | [MS-PI](https://arxiv.org/html/2501.05021) |
| Hard-decision flip count | \(F_i=\sum_t\mathbf1[\hat e_i^{(t)}\ne\hat e_i^{(t-1)}]\), including the initial all-zero decision | **High** | [BP-SF](https://arxiv.org/html/2507.00254v3) |

For probability variation, the final window is \(\max(2,\lceil0.2T\rceil)\) posterior samples.

In the rewinding score:

- \(U_i\) is participation in currently unsatisfied checks;
- \(E_i\) is disagreement between the posterior sign and incoming check messages on unsatisfied checks;
- \(O_i\) is the hard-decision flip count;
- \(D_i=|L_i^{(T)}|\) is final reliability;
- tildes denote within-instance max normalization.

The MS-PI metric is a project adaptation from a published message sign-reversal trigger to a per-variable score: incident edge counts are averaged for each variable. It should not be described as the paper's exact per-qubit formula.

All six raw scores can be computed without the actual injected error. Ground truth enters only when measuring how well they recover the known support.

## 4. Fixed six-component diagnostic vector

The project also tested a label-free, fixed fusion of marginal dynamics:

\[
v_i=(A_i,\,M_i,\,R_i,\,P_i^{(2)},\,F_i^{\mathrm{rate}},\,D_i^{(2)}).
\]

Each component is converted to a tie-aware percentile rank within the current trace. Directions are fixed before evaluation:

- **ambiguity:** low absolute time mean \(A_i\);
- **oscillation:** high mean absolute magnitude, RMS deviation, and period-two amplitude;
- **periodicity:** high sign-flip rate and low lag-two RMS residual.

The directed components are combined into three semantic groups:

\[
G_{\mathrm{ambiguity}}=\operatorname{rank}_{\mathrm{low}}(A_i),
\]

\[
G_{\mathrm{oscillation}}=\operatorname{mean}\bigl(
\operatorname{rank}_{\mathrm{high}}(M_i),
\operatorname{rank}_{\mathrm{high}}(R_i),
\operatorname{rank}_{\mathrm{high}}(P_i^{(2)})\bigr),
\]

\[
G_{\mathrm{periodicity}}=\operatorname{mean}\bigl(
\operatorname{rank}_{\mathrm{high}}(F_i^{\mathrm{rate}}),
\operatorname{rank}_{\mathrm{low}}(D_i^{(2)})\bigr).
\]

The final composite is the equal mean of the three group scores. There are no fitted weights and no support labels in its construction.

The vector outperformed RMS alone on the Gross sweep, but it was not universally better than the strongest scalar. In particular, low absolute time mean was stronger for X-cube and full-window B1, while color d=3 reversed the assumed ambiguity direction.

## 5. Ground-truth evaluation metrics

Let \(s_i\) be a directed per-qubit score where larger means “more likely in \(S\).” These metrics quantify support recovery and **do require the known planted stabilizer support**.

### Directed AUROC

The tie-aware probability that a randomly selected support qubit scores above a randomly selected outside qubit:

\[
\operatorname{AUROC}=
\frac{\#(s_{i\in S}>s_{j\notin S})+\frac12\#(s_{i\in S}=s_{j\notin S})}
{|S|(n-|S|)}.
\]

AUROC 1 is perfect directed ranking, 0.5 is chance, and values below 0.5 indicate direction reversal.

### Retention AUROC

\[
\operatorname{AUROC}_{\mathrm{ret}}=\max(\operatorname{AUROC},1-\operatorname{AUROC}).
\]

This measures whether a scalar retains support information in either direction. It is useful diagnostically but is not directly operational because it uses the better direction after seeing labels.

### Precision at stabilizer weight

Sort all qubits by descending directed score, select the top \(|S|\), and measure the fraction belonging to \(S\):

\[
\operatorname{Precision@}|S|=\frac{|\operatorname{Top}_{|S|}(s)\cap S|}{|S|}.
\]

### Strict support separation and margin

\[
\Delta=\min_{i\in S}s_i-\max_{j\notin S}s_j.
\]

Strict recovery requires \(\Delta>10^{-12}\). This is stronger than AUROC 1 up to the project's numerical tie tolerance and directly asks whether a threshold separates the complete support.

### Support/outside summaries

The evaluation also records support mean, outside mean, support minimum, outside maximum, and the top-ranked qubit indices. These explain why a score can have a good average AUROC but still fail complete support recovery.

### Top-1 support recovery

For a directed score, the top-1 indicator asks only whether the first-ranked
qubit belongs to the full degeneracy support:

\[
H_1=\mathbf 1\!\left[\operatorname*{arg\,max}_i s_i\in S\right].
\]

The deterministic project ordering breaks exact score ties by increasing qubit
index. Because this can make a metric look better or worse solely from qubit
numbering, the exhaustive campaign also records:

- **fractional tie credit:** support members among the tied leaders divided by
  the total tied leaders, equivalent to expected success under random
  tie-breaking;
- **any-tied success:** at least one tied leader is in the support;
- **all-tied success:** every tied leader is in the support;
- **chance rate:** \(|S|/n\), averaged over the evaluated instances.

Top-1 recovery is weaker than AUROC, precision at stabilizer weight, and strict
separation. It is useful for evaluating a one-variable branch decision, but it
still needs the planted support to label that decision as correct.

### Beam support-hit rate

For beam experiments,

\[
\text{support-hit rate}=\frac{\text{selected branch variables in }S}{\text{all selected branch variables}}.
\]

This requires the known support and is an analysis-only measure. The support-oracle branch policy is likewise a control, not an operational decoder.

## 6. Affine-ensemble marginal

The two-member affine experiment averages error probabilities rather than LLRs:

\[
q_{i,\mathrm{ens}}^{(t)}=\frac{q_{i,1}^{(t)}+q_{i,2}^{(t)}}2,
\qquad
L_{i,\mathrm{ens}}^{(t)}=\log\frac{1-q_{i,\mathrm{ens}}^{(t)}}{q_{i,\mathrm{ens}}^{(t)}}.
\]

The direct marginal-trace diagnostics are then applied to \(L_{i,\mathrm{ens}}^{(t)}\). Averaging LLRs directly would not represent the mixture posterior and is not used.

## 7. What the metrics do and do not establish

- A raw score can identify instability without knowing the actual error. Determining whether it identifies the *correct stabilizer support* requires planted-error/support information.
- A high retention AUROC with low directed AUROC means the metric contains information but points in the wrong prescribed direction. Color d=3 is the clearest example.
- Low \(|\bar L|\) can mean genuine uncertainty or cancellation; compare it with mean \(|L|\), RMS, sign flips, and period-two amplitude.
- Window length matters. Short tails emphasize late dynamics; full-window scores can capture transients and can change the winning metric.
- Binary BP and BP4 need not agree because their posterior factorizations and scalar projections differ.
- These metrics diagnose marginal/message dynamics. Logical success, syndrome success, logical error rate, beam branches, and runtime are decoder-performance outcomes rather than degeneracy-support diagnostics.
- In the suppression-regime beam campaign, signed LLR accumulation was the strongest fixed branch selector. Choosing a per-code selector from half-stabilizer support AUROC did not improve ordinary random-error decoding.

## Implementation references

- Core trace metrics, vector construction, support ranking, and BP4 projections: `src/adversarial_errors/diagnostics.py`
- Message-level literature instrumentation: `src/adversarial_errors/batch.py`
- Beam selector implementations: `src/adversarial_errors/beam.py`
- Literature campaign results and source map: `results/literature_diagnostics/RESULTS.md` and `manifest.json`
- Diagnostic-vector results: `results/diagnostic_vector/RESULTS.md`
- Gross RMS sweep: `notebooks/gross_rms_diagnostic.html`
- Reviewed interactive report: `results/adversarial-errors-report.html`
