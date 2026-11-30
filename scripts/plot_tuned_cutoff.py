"""Endpoint-specific decoder tuning and post-tuning failure prediction."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from rank_tuned_cutoff import OUT

risks=pd.read_csv(OUT/'risks.csv.gz')
m=pd.read_csv(OUT/'macro-ranks.csv')
fig,axes=plt.subplots(1,2,figsize=(10.8,4.45),layout='constrained')
a=axes[0]
b=risks[(risks.population=='bb-iid')&(risks.code=='bb144')&(risks.p==.06)&(risks.target=='error')]
matrix=b.pivot(index='family',columns='variant',values='error').sort_values('default')
for i,(family,r) in enumerate(matrix.iterrows()):
    a.plot([100*r.default,100*r.tuned],[i,i],lw=2,color='#82928f')
a.scatter(100*matrix.default,range(len(matrix)),facecolor='white',edgecolors='#955024',s=65,label='Default')
a.scatter(100*matrix.tuned,range(len(matrix)),marker='x',color='#08645d',s=45,label='Tuned')
a.set(yticks=range(len(matrix)),yticklabels=matrix.index,xlabel='Held-out total error (%)',title='BB144 under 6% IID X noise')
a.legend(fontsize=8,loc='lower right')
a=axes[1]
scores=['D','D0','Dsyn','R','sw','J','depth','D+J','D0+J','class_risk']
b=m[(m.family=='all')&(m.design=='natural-X')&(m.variant=='tuned')&m.criterion.isin(scores)]
mat=b.pivot(index='criterion',columns='target',values='brier').sort_values('invalid')
labels={'Dsyn':'Syndrome product','depth':'Refinement depth','class_risk':'Class risk','sw':'Syndrome weight'}
for target,sym,color in [('invalid','o','#08645d'),('error','s','#955024')]:
    a.plot(mat[target],range(len(mat)),marker=sym,c=color,linestyle='none',label='Invalid syndrome' if target=='invalid' else 'Total error')
a.set(yticks=range(len(mat)),yticklabels=[labels.get(i,i) for i in mat.index],
      xlabel='Mean held-out Brier loss (lower is better)',title='Natural X-noise benchmarks')
a.invert_yaxis();a.legend(fontsize=8,loc='lower right')
for ax in axes:
    ax.spines[['top','right']].set_visible(False);ax.grid(axis='x',alpha=.15)
fig.savefig(OUT/'tuning-and-criteria.png',dpi=170)
