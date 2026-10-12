"""Build and execute the Gross RMS diagnostic notebook."""

from __future__ import annotations

import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def build_notebook() -> nbformat.NotebookNode:
    cells = [
        new_markdown_cell(
            """# Binary RMS as a half-stabilizer support diagnostic

## tl;dr

- The original Gross result is real but **not representative of all Gross half-splits**.
- With the original six-iteration tail, RMS strictly recovers the six-qubit stabilizer support in **72 of 720 configurations (10%)**. Every success is split index 0—the same canonical split used in the original report. The remaining nine split classes fail for every translated generator.
- Across the seven existing primary-code instances, RMS strictly recovers support only for **Gross and surface d=7 (2/7)**. Surface d=3 is partially ranked; BB72 and all tested color instances fail.
- A diagnostic therefore is not code-invariant, and in this dataset it is not even split-invariant within one code. Period-two amplitude performs better for Gross at longer windows, but its success also changes sharply with the window.

These are support-ranking results, not proof that the metric detects degeneracy in arbitrary noise. Every evaluated sample was deliberately constructed as a half-stabilizer adversarial error."""
        ),
        new_markdown_cell(
            r"""## Context & Methods

The question is whether a per-qubit tail diagnostic identifies the **full stabilizer support** associated with a known half-stabilizer ambiguity.

For a tail window of width $W$, binary LLR RMS is

$$
R_q = \sqrt{\frac{1}{W}\sum_t (L_{tq}-\bar L_q)^2}.
$$

The primary predeclared success criterion is strict separation: every support qubit must have a larger RMS than every outside qubit. Supporting metrics are precision at the stabilizer weight, tie-aware AUROC, and the separation margin

$$
\min_{q\in S}R_q - \max_{q\notin S}R_q.
$$

### Key Assumptions

- All comparisons use X-sector half-stabilizer errors, depolarizing bit rate $p=0.05$, 20 fixed binary-BP iterations, clip 50, and no damping.
- The primary tail is iterations 15–20. Windows 4, 10, and 20 are sensitivity checks.
- The Gross sweep is exhaustive over all 72 weight-6 X generators and all 10 non-complementary half-splits: $72\times10=720$ configurations.
- Generator translations are related by code symmetry. They are configurations, not 720 statistically independent random samples.

Sources: `results/baseline/*`, `results/distance7/*`, `results/distance11/*`, and `results/gross_rms_sweep/*`."""
        ),
        new_code_cell(
            """from pathlib import Path
import csv
import json

import matplotlib.pyplot as plt
import numpy as np
from IPython.display import HTML, display

from adversarial_errors.diagnostics import rank_support_score, tail_score_vectors

ROOT = Path.cwd()
SWEEP_DIR = ROOT / "results" / "gross_rms_sweep"
PRIMARY_WINDOW = 6

plt.rcParams.update({
    "figure.figsize": (9, 4.8),
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.alpha": 0.22,
})
BLUE = "#2F6B9A"
ORANGE = "#D07A2D"
CHARCOAL = "#2B2B2B"
"""
        ),
        new_markdown_cell("## Data\n\n### 1. Recompute the existing seven-code comparison from stored traces"),
        new_code_cell(
            """existing_runs = [
    ROOT / "results/baseline/01-surface-d3-x",
    ROOT / "results/distance7/01-surface-d7-x",
    ROOT / "results/baseline/02-color-d3-x",
    ROOT / "results/distance7/02-color-d7-x",
    ROOT / "results/distance11/01-color-d11-x",
    ROOT / "results/baseline/03-bb-72-x",
    ROOT / "results/baseline/04-gross-144-x",
]

existing_rows = []
for run_dir in existing_runs:
    manifest = json.loads((run_dir / "manifest.json").read_text())
    with np.load(run_dir / "traces.npz") as traces:
        trace = traces["binary_first_llr"]
    support = manifest["pair"]["stabilizer_support"]
    ranking = rank_support_score(tail_score_vectors(trace, PRIMARY_WINDOW)["rms_deviation"], support)
    existing_rows.append({
        "code": manifest["code"]["name"],
        "weight": len(support),
        "strict": ranking.strict_separation,
        "precision": ranking.precision_at_support_size,
        "auroc": ranking.auroc,
        "margin": ranking.separation_margin,
    })

[(row["code"], row["strict"], round(row["precision"], 3), round(row["auroc"], 3), round(row["margin"], 3)) for row in existing_rows]"""
        ),
        new_markdown_cell("### 2. Load and reconcile the exhaustive Gross sweep"),
        new_code_cell(
            """manifest = json.loads((SWEEP_DIR / "manifest.json").read_text())
summary = json.loads((SWEEP_DIR / "summary.json").read_text())
with (SWEEP_DIR / "instance_metrics.csv").open(newline="", encoding="utf-8") as handle:
    sweep_rows = list(csv.DictReader(handle))

assert summary["instances"] == 720
assert summary["eligible_stabilizers"] == 72
assert summary["splits_per_stabilizer"] == 10
assert summary["unique_pair_hashes"] == 720
assert summary["unique_syndromes"] == 720

primary_rms = [row for row in sweep_rows if row["window"] == "6" and row["metric"] == "rms_deviation"]
assert len(primary_rms) == 720

{
    "instances": len(primary_rms),
    "strict successes": sum(row["strict_separation"] == "True" for row in primary_rms),
    "unique generators": len({row["stabilizer_index"] for row in primary_rms}),
    "unique splits": len({row["split_index"] for row in primary_rms}),
}"""
        ),
        new_markdown_cell("### 3. Independently recompute sampled rows from the retained trace tensor"),
        new_code_cell(
            """with np.load(SWEEP_DIR / "traces.npz") as retained:
    stored_traces = retained["binary_llr"]
    stored_supports = retained["support_mask"]

sample_checks = []
for instance_index in (0, 137, 719):
    score = tail_score_vectors(stored_traces[instance_index], PRIMARY_WINDOW)["rms_deviation"]
    support = np.flatnonzero(stored_supports[instance_index])
    recomputed = rank_support_score(score, support)
    recorded = next(row for row in primary_rms if int(row["instance_index"]) == instance_index)
    assert np.isclose(recomputed.auroc, float(recorded["auroc"]))
    assert np.isclose(recomputed.separation_margin, float(recorded["separation_margin"]))
    assert recomputed.strict_separation == (recorded["strict_separation"] == "True")
    sample_checks.append((instance_index, recomputed.strict_separation, recomputed.auroc, recomputed.separation_margin))
sample_checks"""
        ),
        new_markdown_cell("## Results\n\n### RMS agreement across the existing codes"),
        new_code_cell(
            """labels = [row["code"].replace("surface-toric-", "surface ").replace("color-triangular-", "color ") for row in existing_rows]
positions = np.arange(len(labels))
width = 0.36
fig, ax = plt.subplots()
ax.bar(positions - width / 2, [row["precision"] for row in existing_rows], width, label="Precision@weight", color=BLUE)
ax.bar(positions + width / 2, [row["auroc"] for row in existing_rows], width, label="AUROC", color=ORANGE, hatch="//")
ax.axhline(1.0, color=CHARCOAL, linewidth=1.0)
ax.set_ylim(0, 1.08)
ax.set_ylabel("Support-ranking score (0–1)")
ax.set_title("Six-iteration binary RMS is not code-invariant")
ax.set_xticks(positions, labels, rotation=35, ha="right")
ax.legend(frameon=False, ncol=2)
fig.tight_layout()
plt.show()"""
        ),
        new_code_cell(
            """def as_html_table(rows, columns, formats=None):
    formats = formats or {}
    header = "".join(f"<th>{label}</th>" for _, label in columns)
    body = []
    for row in rows:
        cells = []
        for key, _ in columns:
            value = row[key]
            if key in formats:
                value = formats[key](value)
            cells.append(f"<td>{value}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return HTML("<table><thead><tr>" + header + "</tr></thead><tbody>" + "".join(body) + "</tbody></table>")

display(as_html_table(
    existing_rows,
    [("code", "Code"), ("weight", "Weight"), ("strict", "Strict recovery"), ("precision", "Precision@weight"), ("auroc", "AUROC"), ("margin", "Margin")],
    {"precision": lambda v: f"{v:.3f}", "auroc": lambda v: f"{v:.3f}", "margin": lambda v: f"{v:.3f}"},
))"""
        ),
        new_markdown_cell(
            """Only Gross and surface d=7 achieve strict support separation. Surface d=3 has useful but incomplete ranking. BB72 and the tested color-code instances do not agree with the Gross RMS signature. Notably, BB72's six-iteration **period-two amplitude**, rather than RMS, exactly separates its support in the original run."""
        ),
        new_markdown_cell("### Gross performance is determined by the half-split"),
        new_code_cell(
            """split_rows = []
for split_index in range(10):
    group = [row for row in primary_rms if int(row["split_index"]) == split_index]
    split_rows.append({
        "split": split_index,
        "exact_rate": np.mean([row["strict_separation"] == "True" for row in group]),
        "precision": np.mean([float(row["precision_at_weight"]) for row in group]),
        "auroc": np.mean([float(row["auroc"]) for row in group]),
        "median_margin": float(np.median([float(row["separation_margin"]) for row in group])),
    })

positions = np.arange(10)
width = 0.36
fig, ax = plt.subplots()
ax.bar(positions - width / 2, [row["precision"] for row in split_rows], width, label="Precision@6", color=BLUE)
ax.bar(positions + width / 2, [row["auroc"] for row in split_rows], width, label="AUROC", color=ORANGE, hatch="//")
ax.set_ylim(0, 1.08)
ax.set_xlabel("Canonical half-split index")
ax.set_ylabel("Support-ranking score (0–1)")
ax.set_title("Gross RMS succeeds only for the original split class")
ax.set_xticks(positions)
ax.legend(frameon=False, ncol=2)
fig.tight_layout()
plt.show()

display(as_html_table(
    split_rows,
    [("split", "Split"), ("exact_rate", "Strict recovery rate"), ("precision", "Mean precision@6"), ("auroc", "Mean AUROC"), ("median_margin", "Median margin")],
    {"exact_rate": lambda v: f"{v:.1%}", "precision": lambda v: f"{v:.3f}", "auroc": lambda v: f"{v:.3f}", "median_margin": lambda v: f"{v:.3f}"},
))"""
        ),
        new_markdown_cell(
            """The 72 successful configurations are all translations of split 0. No other split has positive strict separation. Because the Gross construction is translation-symmetric, the sweep demonstrates ten recurring split classes across 72 generator locations rather than 720 independent random cases."""
        ),
        new_markdown_cell("### Window sensitivity and alternative dynamics"),
        new_code_cell(
            """windows = [4, 6, 10, 20]
window_rows = []
for window in windows:
    for metric in ("rms_deviation", "period_two_amplitude"):
        group = [row for row in sweep_rows if int(row["window"]) == window and row["metric"] == metric]
        window_rows.append({
            "window": window,
            "metric": metric,
            "exact_rate": np.mean([row["strict_separation"] == "True" for row in group]),
            "precision": np.mean([float(row["precision_at_weight"]) for row in group]),
            "auroc": np.mean([float(row["auroc"]) for row in group]),
        })

fig, ax = plt.subplots()
for metric, color, marker, label in [
    ("rms_deviation", BLUE, "o", "RMS deviation"),
    ("period_two_amplitude", ORANGE, "s", "Period-two amplitude"),
]:
    group = [row for row in window_rows if row["metric"] == metric]
    ax.plot([row["window"] for row in group], [row["exact_rate"] for row in group], color=color, marker=marker, linewidth=2, label=label)
ax.set_ylim(0, 0.78)
ax.set_xlabel("Tail window (iterations)")
ax.set_ylabel("Strict support-recovery rate")
ax.set_title("Gross support recovery depends strongly on metric and window")
ax.set_xticks(windows)
ax.legend(frameon=False)
fig.tight_layout()
plt.show()

display(as_html_table(
    window_rows,
    [("window", "Window"), ("metric", "Metric"), ("exact_rate", "Strict recovery"), ("precision", "Mean precision@6"), ("auroc", "Mean AUROC")],
    {"exact_rate": lambda v: f"{v:.1%}", "precision": lambda v: f"{v:.3f}", "auroc": lambda v: f"{v:.3f}"},
))"""
        ),
        new_markdown_cell(
            r"""At the predeclared six-iteration tail, RMS recovers 10% of supports. Extending the RMS window does not improve strict recovery beyond 10%. Period-two amplitude reaches 40% at window 10 and 70% over all 20 iterations, showing that diagnostic success depends on both the dynamical feature and the observation horizon.

## Takeaways

1. **RMS is a valid local signature for the original Gross split, not a general Gross diagnostic.** The baseline was a favorable split class.
2. **No tested scalar measure is code-invariant.** Surface d=7 agrees with Gross RMS; surface d=3 is partial; BB72 favors period-two amplitude; the tested color instances favor neither RMS nor period-two support ranking.
3. **The natural next object is a diagnostic vector, not one scalar:** $|\bar L|$, mean $|L|$, RMS, period-two amplitude, lag-two residual, and sign flips, interpreted with code/check geometry and window length.
4. **This sweep measures localization conditional on adversarial examples.** A real detector still needs negative controls—ordinary random errors, other trapping sets, and multiple channel rates—to estimate false-positive rates before any diagnostic can be called a degeneracy detector."""
        ),
    ]
    return new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
    )


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("notebooks/gross_rms_diagnostic.ipynb"))
    parser.add_argument("--no-execute", action="store_true")
    arguments = parser.parse_args()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    notebook = build_notebook()
    if not arguments.no_execute:
        NotebookClient(notebook, timeout=300, kernel_name="python3", resources={"metadata": {"path": str(Path.cwd())}}).execute()
    nbformat.validate(notebook)
    nbformat.write(notebook, arguments.output)
    print(arguments.output)


if __name__ == "__main__":
    main()
