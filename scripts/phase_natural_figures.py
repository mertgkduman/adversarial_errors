"""Figures for natural-noise phase decoding, using saved weighted cohort tables."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

OUT=Path('results/phase-consistency/evaluation')
strata=pd.read_csv(OUT/'strata.csv.gz');gates=pd.read_csv(OUT/'gates.csv.gz')
transfer=pd.read_csv(OUT/'transfer.csv.gz')
fig,axes=plt.subplots(1,3,figsize=(13.8,4.2),layout='constrained')
a=axes[0]
d=strata[(strata.code=='toric-state')&(strata.p==.06)&(strata.method=='Beam')&(strata.gate==0)&(strata.score=='D_ind_syndrome_exact')].sort_values('lo')
assert len(d)==5 and np.isclose(d.mass.sum(),1)
x=np.arange(len(d));a.vlines(x,d.q10,d.q90,color='#9ab5b0',linewidth=5,label='10th–90th percentiles');a.plot(x,d.rm_valid,'o-',color='#075f58',label='Weighted mean')
a.set(xticks=x,xticklabels=[f'[{u:g}, {v:g})' for u,v in zip(d.lo,d.hi)],ylabel='Restricted mean sweeps',xlabel='Exact syndrome consistency deficit (bits)',title='Toric state, Beam, p=0.06')
a.legend(fontsize=7,loc='upper left')
a=axes[1];colors=['#075f58','#b56a39'];x=np.arange(3)
for i,code in enumerate(['toric4','bb18']):
 d=gates[(gates.code==code)&(gates.p==.06)&(gates.method=='Beam')].sort_values('gate')
 assert list(d.gate)==[0,.9,.99]
 a.bar(x+(i-.5)*.37,d.mass,width=.34,color=colors[i],alpha=.25)
 a.plot(x+(i-.5)*.37,d.wrong,'o-',color=colors[i],label=code+' wrong class')
 for j,r in enumerate(d.itertuples()):a.text(j+(i-.5)*.37,r.mass+.018,f'{r.mass:.2f}',ha='center',fontsize=7,color=colors[i])
a.set(xticks=x,xticklabels=['None','≥ 0.90','≥ 0.99'],ylim=(0,1.1),ylabel='Fraction',xlabel='Selected syndrome confidence π*',title='Gate mass and conditional logical error')
a.legend(fontsize=7,loc='center right')
a.text(.02,.46,'Bars: selected mass\nLines: valid wrong-class risk',transform=a.transAxes,fontsize=7)
a=axes[2];splitlabels=[('rate','0.02','p=.02'),('rate','0.06','p=.06'),('rate','0.1','p=.10'),('size','toric3-to-toric4','larger torus'),('logical','k0-to-encoded','k=0 to k>0'),('family','surface-to-bb18','surface to BB18')]
models=[('constant','constant','#8f9d9b'),('basic','basic controls','#075f58'),('basic+class','basic + D class','#b56a39'),('basic+class+response','class + BP response','#735991')]
d=transfer[(transfer.method=='Beam')&(transfer.gate==.99)&(transfer.target=='frac_valid')]
for model,label,col in models:
 vals=[]
 for split,hold,_ in splitlabels:
  q=d[(d.split==split)&(d.holdout.astype(str)==hold)&(d.model==model)]
  assert len(q)==1,(split,hold,model,len(q));vals.append(q.loss.iloc[0])
 a.plot(range(len(vals)),vals,'o-',color=col,label=label,markersize=3)
a.set(xticks=range(len(splitlabels)),xticklabels=[v[2] for v in splitlabels],ylabel='Held-out MSE of normalized restricted mean',title='Beam transfer, π* ≥ 0.99')
a.tick_params(axis='x',labelrotation=32);a.legend(fontsize=7)
for ax in axes:ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.set_axisbelow(True)
fig.savefig(OUT/'natural-strata-gates-transfer.png',dpi=190)

fig,axes=plt.subplots(1,2,figsize=(9.5,3.9),layout='constrained')
d=strata[(strata.code=='toric-state')&(strata.p==.06)&(strata.method=='Beam')&(strata.gate==0)&(strata.score=='D_ind_syndrome_exact')&(strata.lo.isin([.5,2.,4.,8.]))]
for r,col in zip(d.sort_values('lo').itertuples(),['#4169a1','#075f58','#b56a39','#735991']):
 budgets=[1,5,10,20,40,50,80,90]
 survival=[1-getattr(r,'valid_by_'+str(v)) for v in budgets]
 assert np.all(np.diff(survival)<=1e-10)
 axes[0].step(budgets,survival,where='post',color=col,label=f'[{r.lo:g}, {r.hi:g}) bits')
 times=[.05,.1,.5,1,2,5,10];wall=[getattr(r,'wall_survival_'+str(i)) for i in range(len(times))]
 assert np.all(np.diff(wall)<=1e-10)
 axes[1].step(times,wall,where='post',color=col,label=f'[{r.lo:g}, {r.hi:g}) bits')
axes[0].set(xlabel='Summed BP sweeps',ylabel='Probability no valid result by budget',title='Algorithmic work')
axes[1].set(xlabel='Observed wall-time budget (ms)',ylabel='Probability no valid result by budget',title='Measured runtime');axes[1].set_xscale('log')
for ax in axes:ax.set_ylim(-.02,1.03);ax.spines[['top','right']].set_visible(False);ax.grid(axis='y',alpha=.18);ax.legend(fontsize=7)
fig.suptitle('Toric state Beam, p=0.06 · failures remain in survival',fontsize=11)
fig.savefig(OUT/'natural-survival.png',dpi=190)
