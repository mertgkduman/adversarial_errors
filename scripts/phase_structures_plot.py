import csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from phase_structures import OUT
p=list(csv.DictReader(open(OUT/'direct-proposals.csv')))
s=list(csv.DictReader(open(OUT/'local-bp-survival.csv')))
fig,ax=plt.subplots(1,2,figsize=(10,3.8),layout='constrained')
for code in ('toric5','bb72','bb144'):
 q=[x for x in p if x['code']==code]
 ax[0].plot([int(x['M']) for x in q],[int(x['accepted'])/int(x['trials']) for x in q],'o-',label=code)
 ax[0].plot([int(x['M']) for x in q],[float(x['expected']) for x in q],'--',alpha=.5)
ax[0].set(yscale='log',xlabel='Balanced modules',ylabel='Independent proposal acceptance')
for M in (1,2,4):
 q=[x for x in s if x['code']=='bb144' and int(x['M'])==M]
 ax[1].plot([int(x['t']) for x in q],[float(x['frozen']) for x in q],label=f'{M} frozen')
 ax[1].plot([int(x['t']) for x in q],[float(x['simultaneous']) for x in q],ls='--',label=f'{M} unfrozen')
 ax[1].scatter([int(x['t']) for x in q],[float(x['iid_power']) for x in q],marker='x',s=16,color='black')
ax[1].set(xlabel='Bias rounds',ylabel='Probability',ylim=(0,1))
for a in ax:a.legend(fontsize=7);a.spines[['right','top']].set_visible(False)
fig.savefig(OUT/'calibration.png',dpi=170)
