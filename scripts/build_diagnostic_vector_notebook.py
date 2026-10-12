"""Build and execute the marginal-dynamics diagnostic-vector notebook."""

from __future__ import annotations

import argparse
from pathlib import Path

import nbformat
from nbclient import NotebookClient
from nbformat.v4 import new_code_cell, new_markdown_cell, new_notebook


def build_notebook() -> nbformat.NotebookNode:
    cells = [
        new_markdown_cell(
            """# Marginal-dynamics diagnostic vector

## tl;dr

- **Gross, six-iteration tail:** sign-flip rate retains the most support information and by itself strictly recovers all **720/720** supports. Absolute time-mean is nearly as strong (648/720 strict; mean AUROC 0.9995).
- **Across the seven primary code examples:** absolute time-mean has the highest mean orientation-independent retention AUROC (**0.959**). Its useful direction is usually *low magnitude = support*, except for color d=3, where the direction reverses.
- The fixed six-component vector strictly recovers **720/720 Gross supports** at window 6 and **4/7 primary examples**: surface d=3, surface d=7, BB72, and the original Gross example.
- Color d=7 and d=11 obtain high vector AUROC but not strict support recovery. Color d=3 remains the boundary exception and ranks in the wrong direction.

The vector is descriptive, not yet a general degeneracy detector. Its construction never uses the planted support; support labels enter only during evaluation."""
        ),
        new_markdown_cell(
            r"""## Vector definition

For every qubit, the raw vector is

$$
v_q = (|\overline{L}_q|,\; \overline{|L_q|},\; \mathrm{RMS}_q,\; A^{(2)}_q,\; F_q,\; D^{(2)}_q),
$$

where $A^{(2)}$ is period-two amplitude, $F$ is the consecutive-iteration sign-flip rate, and $D^{(2)}$ is the lag-two RMS residual. Each component becomes a tie-aware within-trace percentile. Directions are fixed before evaluation:

- ambiguity: low $|\overline{L}|$;
- oscillation: high mean absolute LLR, RMS, and period-two amplitude;
- periodicity: high sign-flip rate and low lag-two residual.

The three semantic groups are averaged equally, then the group scores are averaged into one composite. This avoids fitted weights and prevents the three correlated amplitude measures from receiving triple weight.

**Retention AUROC** is `max(AUROC, 1-AUROC)`. It asks whether a metric contains support information in either direction; it is not an operational score and can hide a direction reversal."""
        ),
        new_code_cell(
            """from pathlib import Path
import csv
import json

import matplotlib.pyplot as plt
import numpy as np
from IPython.display import HTML, display

from adversarial_errors.diagnostics import build_marginal_diagnostic_vector, rank_support_score

ROOT = Path.cwd()
RESULTS = ROOT / "results" / "diagnostic_vector"
with (RESULTS / "evaluation_metrics.csv").open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle))
summary = json.loads((RESULTS / "summary.json").read_text())
manifest = json.loads((RESULTS / "manifest.json").read_text())

BLUE = "#2F6B9A"
ORANGE = "#D07A2D"
GREEN = "#4B8B6B"
GRAY = "#6D7378"
plt.rcParams.update({
    "figure.figsize": (9, 4.8),
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.axisbelow": True,
    "grid.alpha": 0.22,
})

def table(records, columns, formats=None):
    formats = formats or {}
    head = "".join(f"<th>{label}</th>" for _, label in columns)
    body = []
    for record in records:
        cells = []
        for key, _ in columns:
            value = record[key]
            if key in formats:
                value = formats[key](value)
            cells.append(f"<td>{value}</td>")
        body.append("<tr>" + "".join(cells) + "</tr>")
    return HTML("<table><thead><tr>" + head + "</tr></thead><tbody>" + "".join(body) + "</tbody></table>")
"""
        ),
        new_markdown_cell("## 1. Which scalar retained the most information?"),
        new_code_cell(
            """components = manifest["feature_vector"]["components"]
retention = []
for component in components:
    retention.append({
        "metric": component,
        "primary": summary["aggregate_metrics"][f"existing_primary/window_6/{component}"]["mean_retention_auroc"],
        "gross": summary["aggregate_metrics"][f"gross_sweep/window_6/{component}"]["mean_retention_auroc"],
        "gross_strict": summary["aggregate_metrics"][f"gross_sweep/window_6/{component}"]["strict_recovery_rate"],
    })

positions = np.arange(len(components))
width = 0.36
fig, ax = plt.subplots()
ax.bar(positions - width / 2, [row["primary"] for row in retention], width, color=BLUE, label="Seven primary examples")
ax.bar(positions + width / 2, [row["gross"] for row in retention], width, color=ORANGE, hatch="//", label="720 Gross configurations")
ax.set_ylim(0.45, 1.03)
ax.set_ylabel("Mean orientation-independent retention AUROC")
ax.set_title("Information retention differs by population")
ax.set_xticks(positions, [name.replace("_", "\\n") for name in components])
ax.legend(frameon=False, ncol=2, loc="lower left")
fig.tight_layout()
plt.show()

display(table(
    retention,
    [("metric", "Metric"), ("primary", "Primary mean retention"), ("gross", "Gross mean retention"), ("gross_strict", "Gross directed strict rate")],
    {"primary": lambda value: f"{value:.3f}", "gross": lambda value: f"{value:.3f}", "gross_strict": lambda value: f"{value:.1%}"},
))"""
        ),
        new_markdown_cell(
            """Sign flips are the cleanest short-window Gross feature: all support qubits flip sign more characteristically than all outside qubits in every configuration. Absolute time-mean is the most consistent information carrier across the seven code examples. RMS retains less and often points in the wrong direction for nine of the ten Gross split classes."""
        ),
        new_markdown_cell("## 2. Composite vector across codes"),
        new_code_cell(
            """code_order = [
    "surface-toric-d3", "surface-toric-d7", "color-triangular-d3",
    "color-triangular-d7", "color-triangular-d11", "bb-72", "gross-144",
]
code_rows = []
for code in code_order:
    for window in (6, 20):
        result = summary["existing_code_composite"][f"{code}/window_{window}"]
        code_rows.append({"code": code, "window": window, **result})

fig, axes = plt.subplots(1, 2, figsize=(11, 4.6), sharey=True)
for axis, window in zip(axes, (6, 20)):
    selected = [row for row in code_rows if row["window"] == window]
    colors = [GREEN if row["strict_separation"] else GRAY for row in selected]
    axis.barh(np.arange(len(selected)), [row["directed_auroc"] for row in selected], color=colors)
    axis.set_xlim(0, 1.03)
    axis.set_title(f"Window {window}")
    axis.set_xlabel("Composite AUROC")
    axis.set_yticks(np.arange(len(selected)), [row["code"] for row in selected])
    axis.invert_yaxis()
axes[0].set_ylabel("Code instance")
fig.suptitle("Green means strict recovery; high AUROC alone is not enough")
fig.tight_layout()
plt.show()

display(table(
    [row for row in code_rows if row["window"] == 6],
    [("code", "Code"), ("strict_separation", "Strict"), ("precision_at_weight", "Precision@weight"), ("directed_auroc", "AUROC"), ("separation_margin", "Margin")],
    {"precision_at_weight": lambda value: f"{value:.3f}", "directed_auroc": lambda value: f"{value:.3f}", "separation_margin": lambda value: f"{value:.3f}"},
))"""
        ),
        new_markdown_cell(
            """The vector recovers surface d=3 and BB72 in addition to the cases already found by RMS. Color d=7 and d=11 have strong global ranking but one or more support qubits remain below outside qubits, so strict recovery fails. Color d=3 reverses the main ambiguity direction and remains the exception."""
        ),
        new_markdown_cell("## 3. Gross split and window sensitivity"),
        new_code_cell(
            """gross_composite = [row for row in rows if row["population"] == "gross_sweep" and row["score_name"] == "composite"]
split_rows = []
for window in (6, 20):
    for split in range(10):
        selected = [row for row in gross_composite if int(row["window"]) == window and int(row["split_index"]) == split]
        split_rows.append({
            "window": window,
            "split": split,
            "strict_rate": np.mean([row["strict_separation"] == "True" for row in selected]),
            "precision": np.mean([float(row["precision_at_weight"]) for row in selected]),
            "auroc": np.mean([float(row["directed_auroc"]) for row in selected]),
        })

fig, ax = plt.subplots()
for window, color, marker in [(6, BLUE, "o"), (20, ORANGE, "s")]:
    selected = [row for row in split_rows if row["window"] == window]
    ax.plot([row["split"] for row in selected], [row["strict_rate"] for row in selected], marker=marker, color=color, linewidth=2, label=f"Window {window}")
ax.set_ylim(-0.03, 1.05)
ax.set_xticks(range(10))
ax.set_xlabel("Canonical half-split index")
ax.set_ylabel("Strict support-recovery rate")
ax.set_title("The short-window vector removes Gross split dependence")
ax.legend(frameon=False)
fig.tight_layout()
plt.show()

display(table(
    split_rows,
    [("window", "Window"), ("split", "Split"), ("strict_rate", "Strict rate"), ("precision", "Mean precision@6"), ("auroc", "Mean AUROC")],
    {"strict_rate": lambda value: f"{value:.1%}", "precision": lambda value: f"{value:.3f}", "auroc": lambda value: f"{value:.3f}"},
))"""
        ),
        new_markdown_cell("## 4. Recompute sampled vectors from source traces"),
        new_code_cell(
            """with np.load(ROOT / "results/gross_rms_sweep/traces.npz") as source:
    traces = source["binary_llr"]
    support_masks = source["support_mask"]
with np.load(RESULTS / "feature_vectors.npz") as saved:
    saved_composite = saved["gross_w6_composite"]

checks = []
for index in (0, 137, 719):
    rebuilt = build_marginal_diagnostic_vector(traces[index], 6)
    assert np.array_equal(rebuilt.composite, saved_composite[index])
    ranking = rank_support_score(rebuilt.composite, np.flatnonzero(support_masks[index]))
    checks.append((index, ranking.strict_separation, ranking.precision_at_support_size, ranking.auroc, ranking.separation_margin))
checks"""
        ),
        new_markdown_cell(
            """## Conclusions

1. **The most retained scalar depends on the population.** Sign flips win for the Gross short-window sweep; absolute time-mean wins across code examples.
2. **The fixed vector is materially more robust than RMS on Gross.** It changes six-iteration strict recovery from 10% for RMS to 100%, without using support labels or fitted weights.
3. **It is not universal.** The vector succeeds strictly on 4/7 primary examples. The color family, especially boundary color d=3, still needs geometry- or code-conditioned interpretation.
4. **Longer is not automatically better.** Gross strict recovery falls from 100% at window 6 to 70% at window 20 even though mean AUROC remains 0.998; later dynamics blur the weakest support/outside boundary.
5. **Detector validation remains open.** All evaluated samples are positive half-stabilizer examples. Random-error and trapping-set negative controls are required before choosing thresholds or claiming degeneracy detection."""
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
    parser.add_argument("--output", type=Path, default=Path("notebooks/diagnostic_vector.ipynb"))
    parser.add_argument("--no-execute", action="store_true")
    arguments = parser.parse_args()
    arguments.output.parent.mkdir(parents=True, exist_ok=True)
    notebook = build_notebook()
    if not arguments.no_execute:
        NotebookClient(
            notebook,
            timeout=300,
            kernel_name="python3",
            resources={"metadata": {"path": str(Path.cwd())}},
        ).execute()
    nbformat.validate(notebook)
    nbformat.write(notebook, arguments.output)
    print(arguments.output)


if __name__ == "__main__":
    main()
