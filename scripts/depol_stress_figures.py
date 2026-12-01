"""Plot held-out channel mass and expanded BB rescue outcomes from manifests.

The mass is the fraction of IID test draws rejected by every symmetric BP
baseline; error bars are 95% Wilson binomial intervals. Rescue bars count
individual decoder runs on these accepted hard draws. PriorTilt and Relay use
four seeds per draw, so their run counts are four times the number of draws;
those correlated runs are not independent samples. 'Correct' requires both a
valid syndrome and the correct logical class; 'valid' includes wrong classes.
"""
from __future__ import annotations

import csv
import json
from math import sqrt
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1] / 'results' / 'depol-stress'
METHODS = ('BPGD', 'Beam', 'PriorTilt', 'Relay', 'aSCED')
LABELS = {'bell3': '3 Bell pairs', 'bell': '6 Bell pairs', 'cube': 'Cube',
          'toric-state': 'Toric state', 'color': 'Color', 'toric': 'Toric',
          'toric4': 'Toric d=4', 'bb18': 'BB18', 'hgp3': 'HGP3',
          'bb72': 'BB72', 'bb144': 'Gross (BB144)'}


def wilson(k, n):
    if n <= 0 or not 0 <= k <= n:
        raise ValueError('invalid binomial counts')
    z = 1.959963984540054
    p = k / n
    den = 1 + z*z/n
    center = (p + z*z/(2*n)) / den
    radius = z * sqrt(p*(1-p)/n + z*z/(4*n*n)) / den
    return max(0., center-radius), min(1., center+radius)


def channel_mass(config):
    codes = config['codes']
    fig, axes = plt.subplots(1, 3, figsize=(12, 6.2), sharey=True, constrained_layout=True)
    for ax, rate in zip(axes, config['rates_percent'], strict=True):
        for y, code in enumerate(codes):
            data = json.loads((ROOT / 'metadata' / f'{code}-p{rate:02d}-test.json').read_text())
            k, n = data['accepted'], data['draws']
            if data['name'] != code or data['p_percent'] != rate or data['stream'] != 'test':
                raise ValueError('test metadata identity mismatch')
            p = k/n; lo, hi = wilson(k, n)
            ax.errorbar(p*100, y, xerr=[[100*(p-lo)], [100*(hi-p)]], fmt='o',
                        color='#135d75', capsize=3, markersize=4, linewidth=1.1)
        ax.set_title(f'p = {rate}%')
        ax.set_xlabel('Rejected by all BP settings (%)')
        ax.grid(axis='x', alpha=.2)
        ax.set_xlim(left=0)
    axes[0].set_yticks(range(len(codes)), [LABELS[c] for c in codes])
    axes[0].invert_yaxis()
    fig.suptitle('Held-out IID depolarizing draws: symmetric BP hard-set mass\nPoints: accepted / 256 draws; bars: 95% Wilson intervals', fontsize=13)
    fig.savefig(ROOT / 'channel-mass.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def expanded_summary():
    rows = []
    for code in ('bb72', 'bb144'):
        for p in (6, 10):
            d = json.loads((ROOT / 'expanded' / f'{code}-p{p:02d}.json').read_text())
            if d['code'] != code or d['p_percent'] != p or d['stream'] != 'fresh':
                raise ValueError('expanded metadata identity mismatch')
            for method in METHODS:
                invalid, wrong, correct = d['outcomes'][method]
                trials = invalid + wrong + correct
                expected = d['hard'] * (4 if method in ('PriorTilt', 'Relay') else 1)
                if trials != expected:
                    raise ValueError(f'{code} {p} {method}: unexpected trial count')
                rows.append(dict(code=code, p_percent=p, iid_draws=d['count'],
                                 hard_draws=d['hard'], unique_hard_syndromes=d['unique_hard'],
                                 method=method, trials=trials, invalid=invalid,
                                 valid_wrong=wrong, valid_correct=correct,
                                 valid=wrong+correct, valid_fraction=(wrong+correct)/trials if trials else '',
                                 correct_fraction=correct/trials if trials else '',
                                 matrix_hash=d['matrix'], draw_stream_hash=d['hash_draw_stream']))
    with (ROOT / 'expanded-summary.csv').open('w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    return rows


def rescue_figure(rows):
    fig, axes = plt.subplots(2, 2, figsize=(12, 7.2), constrained_layout=True, sharex=True)
    for ax, (code, p) in zip(axes.flat, ((c,p) for c in ('bb72','bb144') for p in (6,10)), strict=True):
        cell = [r for r in rows if r['code'] == code and r['p_percent'] == p]
        y = np.arange(len(cell))
        valid = [100*r['valid_fraction'] if r['trials'] else 0 for r in cell]
        correct = [100*r['correct_fraction'] if r['trials'] else 0 for r in cell]
        ax.barh(y-.18, valid, height=.32, color='#75aab8', label='Syndrome valid')
        ax.barh(y+.18, correct, height=.32, color='#194f65', label='Valid and correct logical class')
        ax.set_yticks(y, [f"{r['method']} (n={r['trials']})" for r in cell])
        ax.invert_yaxis()
        ax.set_xlim(0, 100)
        ax.set_xlabel('Fraction of decoder runs (%)')
        ax.set_title(f"{LABELS[code]}, p={p}% — {cell[0]['hard_draws']} hard / {cell[0]['iid_draws']:,} draws")
        ax.grid(axis='x', alpha=.2)
        ax.set_axisbelow(True)
    fig.suptitle('Rescue outcomes on independently sampled hard draws\nPriorTilt and Relay: four correlated seeded runs per hard draw', fontsize=13)
    handles, labels = axes[0,0].get_legend_handles_labels()
    fig.legend(handles, labels, loc='outside lower center', ncol=2, frameon=False)
    fig.savefig(ROOT / 'bb-rescue.png', dpi=180, bbox_inches='tight')
    plt.close(fig)


def main():
    config = json.loads((ROOT / 'config.json').read_text())
    channel_mass(config)
    rescue_figure(expanded_summary())


if __name__ == '__main__':
    main()
