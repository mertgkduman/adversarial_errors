"""Build and execute the exhaustive even-weight-candidate analysis notebook."""

from __future__ import annotations

from pathlib import Path

import nbformat as nbf
from nbclient import NotebookClient
from nbconvert import HTMLExporter

ROOT = Path(__file__).resolve().parents[1]
NOTEBOOK = ROOT / "notebooks/even_weight_candidates.ipynb"
HTML = ROOT / "notebooks/even_weight_candidates.html"


def markdown(text: str):
    return nbf.v4.new_markdown_cell(text)


def code(text: str):
    return nbf.v4.new_code_cell(text)


def build() -> None:
    cells = [
        markdown(
            r"""# Exhaustive half-stabilizer enumeration: 4D toric, X-cube, and B1

**Summary first; complete aggregate results and trace access follow.** This report enumerates every non-complementary half-split of every X- and Z-generator in periodic 4D toric \(L=2\), X-cube \(L=3\), and the B1 \([[882,24]]\) lifted-product code, validates the half/complement posterior equivalence, and compares binary BP with BP4 for 20 fixed iterations at \(p=0.05\).

The support target is the full degeneracy support: selected half **union** complementary half. Larger directed score means “more likely on that support.” Identical syndromes are decoded once, but every pair remains independently validated and scored."""
        ),
        code(
            """from pathlib import Path
import csv, html, json
import numpy as np
import matplotlib.pyplot as plt
from IPython.display import HTML, display

ROOT = Path.cwd()
RESULTS = ROOT / 'results/even_weight_candidates'
FIGURES = RESULTS / 'report_figures'
FIGURES.mkdir(exist_ok=True)
manifest = json.loads((RESULTS / 'manifest.json').read_text())
cases = manifest['cases']
COLORS = {'binary': '#31688e', 'bp4': '#e76f51', 'support': '#d1495b', 'outside': '#457b9d'}
plt.rcParams.update({'figure.dpi': 120, 'axes.spines.top': False, 'axes.spines.right': False})

def table(headers, rows, formats=None):
    formats = formats or {}
    out = ['<div class="table-wrap"><table><thead><tr>']
    out += [f'<th>{html.escape(str(h))}</th>' for h in headers]
    out.append('</tr></thead><tbody>')
    for row in rows:
        out.append('<tr>')
        for h, value in zip(headers, row):
            if h in formats and isinstance(value, (int, float)):
                value = formats[h].format(value)
            out.append(f'<td>{html.escape(str(value))}</td>')
        out.append('</tr>')
    out.append('</tbody></table></div>')
    return HTML(''.join(out))

components = ['abs_time_mean','mean_absolute','rms_deviation','period_two_amplitude','sign_flip_rate','lag_two_residual']
all_scores = components + ['ambiguity','oscillation','periodicity','composite']
records = []
for case in cases:
    for decoder in ('binary','bp4'):
        for window in (6,20):
            for score in all_scores:
                s = case['metric_summaries'][f'{decoder}/window_{window}/{score}']
                records.append({'code':case['code'],'sector':case['sector'],'decoder':decoder,'window':window,'score':score,**s})
len(records)"""
        ),
        markdown("## Executive summary"),
        code(
            """total_pairs = manifest['population']['pairs']
unique = manifest['population']['unique_syndromes']
artifact_mib = sum(path.stat().st_size for path in RESULTS.rglob('*') if path.is_file()) / 2**20
cards = f'''<div class="cards">
<div><b>{total_pairs:,}</b><span>validated half-pairs</span></div>
<div><b>{unique:,}</b><span>unique syndrome traces per decoder</span></div>
<div><b>20</b><span>fixed BP iterations</span></div>
<div><b>{artifact_mib:.0f} MiB</b><span>retained results and full traces</span></div></div>'''
display(HTML(cards))

summary_rows=[]
for case in cases:
    for decoder in ('binary','bp4'):
        for window in (6,20):
            subset=[r for r in records if r['code']==case['code'] and r['sector']==case['sector'] and r['decoder']==decoder and r['window']==window]
            best=max((r for r in subset if r['score'] in components), key=lambda r:r['mean_directed_auroc'])
            composite=next(r for r in subset if r['score']=='composite')
            summary_rows.append((case['code'],case['sector'].upper(),decoder,window,best['score'],best['mean_directed_auroc'],composite['mean_directed_auroc'],composite['strict_recovery_rate']))
display(table(['Code','Sector','Decoder','Window','Best fixed-direction component','Best AUROC','Vector AUROC','Vector strict rate'], summary_rows,
              {'Best AUROC':'{:.3f}','Vector AUROC':'{:.3f}','Vector strict rate':'{:.1%}'}))"""
        ),
        markdown(
            """### What the exhaustive population says

- **4D toric is the clean success case.** At tail window 6, BP4's low absolute time-mean ranks every support qubit ahead of every non-support qubit for all 1,280 X/Z pairs. The composite is nearly as strong: 99.4% strict recovery in X and 97.2% in Z.
- **X-cube cube checks are qualitatively harder.** For all 12,474 weight-12 X-sector pairs, no tested metric or the composite achieves strict full-support recovery. The best mean AUROC is the low absolute time-mean: 0.758/0.817 at window 6 and 0.939/0.945 at window 20 for binary/BP4.
- **X-cube weight-4 Z checks are highly rank-informative but tie-heavy.** Low absolute time-mean reaches mean AUROC 0.987, yet strict recovery is usually zero because many qubits tie at the boundary.
- **B1 becomes perfectly separable with the full trajectory.** At window 20, low absolute time-mean has AUROC 1.000 and strict support recovery for all 8,820 B1 pairs under both binary BP and BP4. At window 6 the best AUROC is 0.965 for binary and 0.968 for BP4, but strict separation is not yet consistent.
- **The vector is not universally better than a single metric.** It helps 4D toric at window 6, but loses to low absolute time-mean in X-cube and B1. For B1, `mean_absolute` is almost perfectly informative in the *low* direction—the opposite of the original vector hypothesis—so fixed fusion actively dilutes the strongest signal.

These are support-localization diagnostics, not claims that BP successfully decoded the injected representative."""
        ),
        code(
            """# Best component versus the composite, mean directed AUROC at window 6.
labels=[]; best_values=[]; composite_values=[]
for case in cases:
    for decoder in ('binary','bp4'):
        subset=[r for r in records if r['code']==case['code'] and r['sector']==case['sector'] and r['decoder']==decoder and r['window']==6]
        best=max((r for r in subset if r['score'] in components), key=lambda r:r['mean_directed_auroc'])
        comp=next(r for r in subset if r['score']=='composite')
        labels.append(f"{case['code']} {case['sector'].upper()}\\n{decoder}")
        best_values.append(best['mean_directed_auroc']); composite_values.append(comp['mean_directed_auroc'])
x=np.arange(len(labels)); width=.36
fig,ax=plt.subplots(figsize=(max(12,1.25*len(labels)),4.8))
ax.bar(x-width/2,best_values,width,label='best component',color='#2a9d8f')
ax.bar(x+width/2,composite_values,width,label='composite vector',color='#6c5ce7')
ax.axhline(.5,color='#888',lw=1,ls='--'); ax.set_ylim(.45,1.03); ax.set_ylabel('Mean directed AUROC')
ax.set_xticks(x,labels,rotation=22,ha='right'); ax.legend(ncol=2); ax.set_title('The fixed vector does not dominate the best component')
plt.tight_layout(); fig.savefig(FIGURES/'best-component-vs-vector.png',bbox_inches='tight'); plt.show()"""
        ),
        markdown("## Metric map: where each signal works"),
        code(
            """# Heat map for every score at window 6.
rows=[]; matrix=[]
for case in cases:
    for decoder in ('binary','bp4'):
        rows.append(f"{case['code']} {case['sector'].upper()} / {decoder}")
        matrix.append([next(r['mean_directed_auroc'] for r in records if r['code']==case['code'] and r['sector']==case['sector'] and r['decoder']==decoder and r['window']==6 and r['score']==score) for score in all_scores])
matrix=np.asarray(matrix)
fig,ax=plt.subplots(figsize=(12,max(5.5,.6*len(rows)))); im=ax.imshow(matrix,vmin=0,vmax=1,cmap='RdYlGn',aspect='auto')
ax.set_xticks(range(len(all_scores)),[s.replace('_','\\n') for s in all_scores],fontsize=8)
ax.set_yticks(range(len(rows)),rows,fontsize=8)
for i in range(matrix.shape[0]):
    for j in range(matrix.shape[1]): ax.text(j,i,f'{matrix[i,j]:.2f}',ha='center',va='center',fontsize=7,color='black')
fig.colorbar(im,ax=ax,label='Mean directed AUROC'); ax.set_title('Window 6 support-ranking performance')
plt.tight_layout(); fig.savefig(FIGURES/'metric-map-window6.png',bbox_inches='tight'); plt.show()"""
        ),
        markdown(
            """The red `mean_absolute` cells are not absence of information: their **retention AUROC** is often high, but their learned direction would need to be *low*, opposite to the vector's original cross-code hypothesis. This is direct evidence that a useful diagnostic representation may be reusable while its direction or fusion rule is not code-invariant."""
        ),
        markdown("## Representative iteration traces and time-averaged marginals"),
        code(
            """def first_pair_and_trace(case):
    case_dir=RESULTS/f"{case['code']}-{case['sector']}"
    with (case_dir/'pairs.csv').open() as f: pair=next(csv.DictReader(f))
    shard=np.load(case_dir/'trace_shards'/f"shard-{int(pair['trace_shard']):03d}.npz")
    offset=int(pair['trace_offset'])
    support=np.fromstring(pair['stabilizer_support'],sep=' ',dtype=int)
    return pair, shard, offset, support

fig,axes=plt.subplots(len(cases),2,figsize=(12,2.75*len(cases)),sharex=True)
for row,case in enumerate(cases):
    pair,shard,offset,support=first_pair_and_trace(case)
    n=shard['binary_llr'].shape[2]; outside=np.setdiff1d(np.arange(n),support)
    for col,(decoder,key) in enumerate((('binary','binary_llr'),('bp4','bp4_sector_llr'))):
        trace=shard[key][offset]
        ax=axes[row,col]
        ax.plot(np.arange(1,21),trace[:,support].mean(axis=1),label='support mean',color=COLORS['support'],lw=2)
        ax.plot(np.arange(1,21),trace[:,outside].mean(axis=1),label='outside mean',color=COLORS['outside'],lw=2)
        ax.axhline(0,color='#999',lw=.8); ax.set_title(f"{case['code']} {case['sector'].upper()} / {decoder}")
        ax.set_ylabel('sector LLR');
        if row==0: ax.legend(fontsize=8)
for ax in axes[-1]: ax.set_xlabel('Iteration')
plt.tight_layout(); fig.savefig(FIGURES/'representative-traces.png',bbox_inches='tight'); plt.show()"""
        ),
        code(
            """# The requested |time-average| marginal, by physical qubit, for the same representative pairs.
fig,axes=plt.subplots(len(cases),2,figsize=(12,2.5*len(cases)),sharey=False)
for row,case in enumerate(cases):
    pair,shard,offset,support=first_pair_and_trace(case)
    for col,decoder in enumerate(('binary','bp4')):
        values=shard[f'{decoder}_abs_time_mean_w6'][offset]
        colors=np.full(values.size,'#a8dadc',dtype=object); colors[support]=COLORS['support']
        axes[row,col].bar(np.arange(values.size),values,color=colors,width=.9)
        axes[row,col].set_title(f"{case['code']} {case['sector'].upper()} / {decoder}")
        axes[row,col].set_ylabel('|mean LLR|, tail 6')
for ax in axes[-1]: ax.set_xlabel('Qubit index')
plt.tight_layout(); fig.savefig(FIGURES/'representative-time-averages.png',bbox_inches='tight'); plt.show()"""
        ),
        markdown("## Exhaustive aggregate tables"),
        code(
            """for case in cases:
    display(HTML(f"<h3>{case['code']} — {case['sector'].upper()} sector ({case['pairs']:,} pairs)</h3>"))
    rows=[]
    for decoder in ('binary','bp4'):
        for window in (6,20):
            for score in all_scores:
                r=next(x for x in records if x['code']==case['code'] and x['sector']==case['sector'] and x['decoder']==decoder and x['window']==window and x['score']==score)
                rows.append((decoder,window,score,r['mean_directed_auroc'],r['mean_retention_auroc'],r['mean_precision_at_weight'],r['strict_recovery_rate'],r['minimum_directed_auroc']))
    display(table(['Decoder','Window','Score','Mean AUROC','Retention AUROC','Mean precision','Strict rate','Min AUROC'],rows,
                  {'Mean AUROC':'{:.4f}','Retention AUROC':'{:.4f}','Mean precision':'{:.4f}','Strict rate':'{:.2%}','Min AUROC':'{:.4f}'}))"""
        ),
        markdown("## Population, reproducibility, and complete artifacts"),
        code(
            """population_rows=[]
for case in cases:
    population_rows.append((case['code'],case['sector'].upper(),case['check_weights'],case['eligible_stabilizers'],case['pairs'],case['unique_syndromes'],case['decode_reuse_count'],case['trace_shards']))
display(table(['Code','Sector','Weights','Generators','Pairs','Unique syndromes','Reused decodes','Trace shards'],population_rows))"""
        ),
        markdown(
            """### Artifact guide

Each case directory below contains:

- `pairs.csv`: every stabilizer/split, both half supports, complete support, proof flags, pair hash, and exact trace pointer;
- `metrics.csv`: all 10 scores × 2 windows × 2 decoders for every pair;
- `trace_shards/*.npz`: complete binary LLR and four-state BP4 traces, BP4 sector projections, syndromes, operational outcomes, and both requested time-average marginal definitions;
- `summary.json`: the aggregates rendered above; `_COMPLETE.json`: sizes and SHA-256 hashes.

Direct directories: [4D toric X](../results/even_weight_candidates/toric-4d-l2-x/) · [4D toric Z](../results/even_weight_candidates/toric-4d-l2-z/) · [X-cube X](../results/even_weight_candidates/x-cube-l3-x/) · [X-cube Z](../results/even_weight_candidates/x-cube-l3-z/) · [B1 X](../results/even_weight_candidates/b1-lifted-product-882-x/) · [B1 Z](../results/even_weight_candidates/b1-lifted-product-882-z/) · [top-level manifest](../results/even_weight_candidates/manifest.json)

The B1 constructor is source-locked to Appendix B of [Panteleev and Kalachev, *Degenerate Quantum LDPC Codes With Good Finite Length Performance*](https://arxiv.org/abs/1904.02703): lift 63, the published `ghpc_3_3_N882_K24` polynomial matrices, and resulting `[[882,24,d]]` CSS checks. The local constructor tests independently verify dimensions, rank, commutation, and row/column weights before the campaign runs.

Reproduce with:

```bash
PYTHONPATH=src .venv/bin/python scripts/run_even_weight_candidate_sweep.py
PYTHONPATH=src .venv/bin/python scripts/build_even_weight_candidates_notebook.py
```

The batch equivalence tests are in `tests/test_batch.py`; the campaign was also checked for exact pair/metric counts, finite trace arrays, and trace-index coverage."""
        ),
    ]
    notebook = nbf.v4.new_notebook(
        cells=cells,
        metadata={
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
    )
    NOTEBOOK.parent.mkdir(parents=True, exist_ok=True)
    nbf.write(notebook, NOTEBOOK)
    executed = NotebookClient(notebook, timeout=600, kernel_name="python3", resources={"metadata": {"path": str(ROOT)}}).execute()
    nbf.write(executed, NOTEBOOK)
    exporter = HTMLExporter()
    exporter.exclude_input_prompt = True
    exporter.exclude_output_prompt = True
    body, _ = exporter.from_notebook_node(executed)
    style = """
<style>
body { color:#14213d; } .jp-Notebook { max-width: 1280px; margin:auto; }
.cards { display:grid; grid-template-columns:repeat(4,minmax(150px,1fr)); gap:14px; margin:20px 0; }
.cards div { background:#f4f7fb; border-left:5px solid #6c5ce7; border-radius:8px; padding:18px; }
.cards b { display:block; font-size:1.65rem; } .cards span { color:#52606d; }
.table-wrap { overflow-x:auto; max-height:720px; overflow-y:auto; border:1px solid #d9e2ec; border-radius:6px; }
table { border-collapse:collapse; width:100%; font-size:13px; } th { position:sticky; top:0; background:#243b53; color:white; }
th,td { padding:7px 9px; border-bottom:1px solid #d9e2ec; text-align:right; white-space:nowrap; }
th:nth-child(1),td:nth-child(1),th:nth-child(3),td:nth-child(3) { text-align:left; } tbody tr:nth-child(even){background:#f7f9fc;}
@media(max-width:800px){.cards{grid-template-columns:1fr 1fr;}}
</style>
"""
    body = body.replace("</head>", style + "</head>")
    HTML.write_text(body, encoding="utf-8")
    print(f"wrote {NOTEBOOK}")
    print(f"wrote {HTML}")


if __name__ == "__main__":
    build()
