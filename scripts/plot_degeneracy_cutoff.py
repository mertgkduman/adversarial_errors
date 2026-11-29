"""Three tests of a channel cutoff at physical error rate 0.06."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from analyze_degeneracy_cutoff import OUT

palette=['#10665e','#a24e21','#50659c','#805982']
fig,axes=plt.subplots(1,3,figsize=(12.6,3.9),layout='constrained')
b=pd.read_csv(OUT/'bins.csv');a=axes[0]
for method,label,color in [('SPA','sum-product BP',palette[0]),('map','exact hard bit MAP',palette[1])]:
    d=b[(b.code=='toric4')&(b.p==.06)&(b.method==method)&(b.lo<8)]
    a.plot(range(len(d)),d.invalid,'o-',label=label,color=color,ms=4)
a.set(xticks=range(5),xticklabels=['0–½','½–1','1–2','2–4','4–8'],ylim=(-.04,1.06),
      ylabel='Syndrome failure probability',xlabel='Within-class score interval (bits)',title='Unrestricted toric [[32,2,4]]')
a.legend(loc='lower right',fontsize=8)
a=axes[1];levels=pd.read_csv(OUT/'levels.csv')
for method,color in zip(['Beam','PriorTilt','Relay'],palette):
    d=levels[(levels.code=='bb144')&(levels.method==method)]
    a.plot(d.m,d.stage,'o-',color=color,ms=4,label=method)
a.set(xlabel='Balanced stabilizer components',ylabel='Mean stage, failures at cap + 1',
      title='Restricted BB [[144,12,12]]',xticks=[0,2,4,6,8],ylim=(-.3,9.6))
a.legend(fontsize=8,loc='center right')
a=axes[2];d=pd.read_csv(OUT/'geometry.csv')
d=d[(d.code=='bb144')&(d.population=='bb-targeted')&(d.method=='SPA')].set_index('first').loc[[2,3,-1]]
a.bar(range(3),d.invalid,color=[palette[2],palette[2],palette[0]],width=.65)
for j,(_,row) in enumerate(d.iterrows()):
    a.text(j,row.invalid+.025,f"{row['invalid']:.0%}\n{int(row['rows'])} draws",ha='center',fontsize=8)
a.set(xticks=range(3),xticklabels=['2','3','never'],ylim=(0,1.22),xlabel='First feasible refinement round',
      ylabel='Sum-product BP failure probability',title='Planted BB144, fixed D = 5 bits')
for a in axes:
    a.spines[['right','top']].set_visible(False)
    a.grid(axis='y',color='#e4e8e8',lw=.6);a.set_axisbelow(True)
fig.savefig(OUT/'cutoff-evidence.png',dpi=190)
