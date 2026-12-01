"""Plot held-out short min-sum and baseline-first cascade outcomes."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.ticker import FixedLocator, StrMethodFormatter
import numpy as np


OUT = Path(__file__).resolve().parents[1] / "results" / "short-ms"
SELECTED = {"bb72": "BB72", "bb144": "Gross (BB144)", "hgp450": "HGP450"}
CONTROLS = {
    "plain_bp4": ("Untuned BP4", "#336a98", "s"),
    "plain_sector": ("Untuned CSS sectors", "#b46715", "^"),
    "local": ("Code-tuned min-sum", "#162333", "o"),
}
RESCUES = {
    "BPGD": ("#336a98", "o"),
    "Beam": ("#157766", "s"),
    "Relay": ("#a76816", "^"),
    "PriorTilt": ("#785c9c", "P"),
    "aSCED": ("#587a96", "v"),
}
BASELINE = ("#162333", "D")
FLOOR = ("#a34843", "x")


def read_cell(directory, name, p, methods):
    stem = directory / "cells" / f"{name}-p{p:02d}"
    meta = json.loads(stem.with_suffix(".json").read_text())
    if (meta["code"], meta["p"], meta["methods"]) != (name, p, methods):
        raise ValueError(f"unexpected metadata in {stem.name}")
    count = meta["count"]
    with np.load(stem.with_suffix(".npz"), allow_pickle=False) as data:
        controls = {key: data[f"{key}_outcome"] for key in CONTROLS}
        routed = np.count_nonzero(controls["local"] == 0)
        rescue = data["rescue_outcome"]
    if (count < 1 or rescue.shape != (routed, len(methods))
            or any(arr.shape != (count,) for arr in controls.values())
            or any(not np.isin(arr, (0, 1, 2)).all() for arr in (*controls.values(), rescue))):
        raise ValueError(f"unexpected outcome arrays in {stem.name}")
    failures = {key: np.count_nonzero(arr != 2) for key, arr in controls.items()}
    floor = failures["local"] - routed
    cascades = failures["local"] - np.count_nonzero(rescue == 2, axis=0)
    if np.any((cascades < floor) | (cascades > failures["local"])):
        raise ValueError(f"cascade counts violate the routing bound in {stem.name}")
    return {
        "controls": {key: 100 * value / count for key, value in failures.items()},
        "floor": 100 * floor / count,
        "cascade": dict(zip(methods, 100 * cascades / count, strict=True)),
    }


def percent_axis(axis, *, horizontal):
    # A linear region preserves measured zeros and separates small nonzero rates.
    apply_scale = axis.set_xscale if horizontal else axis.set_yscale
    apply_limit = axis.set_xlim if horizontal else axis.set_ylim
    ticks = axis.xaxis if horizontal else axis.yaxis
    apply_scale("symlog", linthresh=0.5)
    apply_limit(-0.06, 108)
    ticks.set_major_locator(FixedLocator([0, 0.5, 2, 10, 50, 100]))
    ticks.set_major_formatter(StrMethodFormatter("{x:g}"))
    axis.grid(axis="x" if horizontal else "y", color="#e1e8ef", linewidth=0.75)
    axis.set_axisbelow(True)


def clean(axis):
    axis.spines[["top", "right"]].set_visible(False)
    axis.spines[["bottom", "left"]].set_color("#a8b8c6")
    axis.tick_params(colors="#405469", length=3)


def title(axis, value):
    axis.set_axis_off()
    axis.text(0.0, 0.57, value, fontsize=12, fontweight="bold", color="#162333",
              ha="left", va="center", transform=axis.transAxes)


def legend(axis, handles):
    axis.set_axis_off()
    axis.legend(handles=handles, ncols=len(handles), loc="center", frameon=False, fontsize=9,
                handletextpad=0.5, columnspacing=1.6)


def make_plot(directory, destination):
    design = json.loads((directory / "design.json").read_text())
    codes, rates, methods = design["codes"], design["rates_percent"], design["rescue_methods"]
    if len(rates) != 3 or set(methods) != set(RESCUES) or not set(SELECTED) <= set(codes):
        raise ValueError("the figure expects three rates, all native rescues, and the selected codes")
    rows = {(name, p): read_cell(directory, name, p, methods) for name in codes for p in rates}

    fig = plt.figure(figsize=(11.2, 8.6), layout="constrained", facecolor="white")
    grid = fig.add_gridspec(6, 3, height_ratios=(0.4, 4.6, 0.55, 0.42, 3.7, 0.6))
    title(fig.add_subplot(grid[0, :]), "Short min-sum on held-out depolarizing errors")
    for column, p in enumerate(rates):
        axis = fig.add_subplot(grid[1, column])
        positions = np.arange(len(codes))
        for y in positions[::2]:
            axis.axhspan(y - 0.5, y + 0.5, color="#f4f7fa", zorder=0)
        for (key, (_, color, marker)), offset in zip(CONTROLS.items(), (-0.22, 0, 0.22), strict=True):
            values = [rows[name, p]["controls"][key] for name in codes]
            axis.scatter(values, positions + offset, color=color, marker=marker, s=22,
                         edgecolors="white", linewidths=0.35, zorder=3)
        axis.set_title(f"Physical p = {p}%", pad=6, fontsize=10, color="#162333")
        axis.set_yticks(positions, labels=[name.upper() for name in codes] if column == 0 else [])
        axis.set_ylim(len(codes) - 0.5, -0.5)
        axis.set_xlabel("Logical FER (% of IID shots)", fontsize=9)
        percent_axis(axis, horizontal=True)
        clean(axis)
        axis.tick_params(axis="y", length=0, labelsize=8)
        axis.tick_params(axis="x", labelsize=8)
    handles = [Line2D([], [], label=label, color=color, marker=marker, linestyle="none", markersize=5)
               for label, color, marker in CONTROLS.values()]
    legend(fig.add_subplot(grid[2, :]), handles)

    title(fig.add_subplot(grid[3, :]), "Baseline-first cascades on three code instances")
    for column, (name, label) in enumerate(SELECTED.items()):
        axis = fig.add_subplot(grid[4, column])
        group = [rows[name, p] for p in rates]
        axis.plot(rates, [r["controls"]["local"] for r in group], color=BASELINE[0], marker=BASELINE[1],
                  linewidth=1.6, markersize=4, zorder=4)
        for method in methods:
            color, marker = RESCUES[method]
            axis.plot(rates, [r["cascade"][method] for r in group], color=color, marker=marker,
                      linewidth=1.1, markersize=4, alpha=0.9)
        axis.plot(rates, [r["floor"] for r in group], color=FLOOR[0], marker=FLOOR[1],
                  linewidth=1.3, markersize=5, linestyle="--", zorder=5)
        axis.set_title(label, pad=6, fontsize=10, color="#162333")
        axis.set_xticks(rates)
        axis.set_xlabel("Physical p (%)", fontsize=9)
        if column == 0:
            axis.set_ylabel("Logical FER (% of IID shots)", fontsize=9)
        else:
            axis.tick_params(labelleft=False)
        percent_axis(axis, horizontal=False)
        clean(axis)
        axis.tick_params(labelsize=8)
    handles = [Line2D([], [], label="Code-tuned min-sum", color=BASELINE[0], marker=BASELINE[1], markersize=4)]
    handles.extend(Line2D([], [], label=l, color=c, marker=m, markersize=4) for l, (c, m) in RESCUES.items())
    handles.append(Line2D([], [], label="Baseline valid-wrong floor", color=FLOOR[0], marker=FLOOR[1],
                          linestyle="--", markersize=5))
    legend(fig.add_subplot(grid[5, :]), handles)
    fig.savefig(destination, dpi=190)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--directory", type=Path, default=OUT)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    make_plot(args.directory, args.output or args.directory / "short-ms-performance.png")


if __name__ == "__main__":
    main()
