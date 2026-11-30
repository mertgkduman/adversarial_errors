"""Audit probability laws, selection, identity residuals and independent readout."""
import gzip
import json
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from phase_metric import OUT

rows=[]
for path in sorted(OUT.glob('*.jsonl.gz')):
    with gzip.open(path,'rt') as f:rows.extend(map(json.loads,f))
d=pd.DataFrame(rows)
assert not d.duplicated(['code','p','s']).any()
audit=[]
for (code,p),g in d.groupby(['code','p']):
    assert abs(g.weight.sum()-1)<1e-10
    assert np.max(np.abs(g.H_E-g.H_L-g.H_D))<1e-9
    for gate in (0.,.9,.99):
        h=g[g.pi_star>=gate]
        mass=h.weight.sum()
        if not mass:continue
        # Selection by syndrome leaves the within-syndrome posterior unchanged.
        assert np.allclose(h.weight/mass,h.weight/g.weight.sum()/mass,rtol=0,atol=1e-14)
        for score in ['D_ind_syndrome_exact','D_ind_class_exact','D_ind_syndrome_bp']:
            audit.append(dict(code=code,p=p,confidence_gate=gate,score=score,selected_mass=mass,
                              mean=np.average(h[score],weights=h.weight),max=h[score].max(),
                              failure=np.average(1-h.bp_valid,weights=h.weight)))
pd.DataFrame(audit).to_csv(OUT/'summary.csv',index=False)
fig,ax=plt.subplots(figsize=(5.2,3.6),layout='constrained')
rng=np.random.default_rng(1213)
for b in [0,1,2,3,4,5]:
    A=2.**-b
    N=3000
    draws=rng.geometric(A,size=N)
    bins=np.arange(0,min(2**b*5,100)+1)
    empirical=np.array([np.mean(draws>k) for k in bins])
    ax.plot(bins,empirical,label=f'b={b}')
    ax.plot(bins,(1-A)**bins,':',color=ax.lines[-1].get_color())
ax.set(xlabel='Number of independent proposals',ylabel='Probability none is valid',ylim=(0,1.05))
ax.legend(fontsize=7,ncol=2)
fig.savefig(OUT/'acceptance-calibration.png',dpi=150)
print(len(d),'syndrome-rate records',len(d.code.unique()),'codes')
