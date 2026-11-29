"""Plot score localization and horizon-dependent success from archived aggregates."""
import csv
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
from matplotlib import pyplot as plt

OUT=Path('results/intervention-symmetry')
def read(stem):
    with (OUT/(stem+'.csv')).open() as f:
        return [r for r in csv.DictReader(f) if float(r['p'])==.06]

def value(rows,**keys):
    return 100*next(float(r['value']) for r in rows if all(r[k]==v for k,v in keys.items()))

def main():
    codes=['bell','cube','toric-state','toric','bb72']
    scores=read('scores');horizons=read('horizons')
    fig,axes=plt.subplots(1,3,figsize=(13.2,4.3),width_ratios=(1.23,1,1),layout='constrained')
    ax=axes[0]
    x=np.arange(len(codes))
    for offset,rule,m,style,color,name in [(-.17,'beam_sum','hit','o','#116662','Beam cumulative'),(0,'signed_window','hit','s','#b54b20','Smallest signed sum'),(.17,'beam_sum','random','x','#444444','Uniform qubit')]:
        ax.plot(x+offset,[value(scores,code=c,rule=rule,metric=m) for c in codes],style,color=color,label=name)
    ax.set_xticks(x,['Bell','Cube','Toric\nstate','Toric\nk=2','BB72'])
    ax.set_ylabel('Top choice on a differing qubit (%)')
    ax.set_title('Before intervention')
    ax.legend(fontsize=8,loc='lower left')
    for ax,c,title in zip(axes[1:],['cube','bb72'],['Cube stabilizer state','BB72 tied challenges']):
        for arm,name,style,color in [('aligned_1.0','Aligned, norm 1','o-','#116662'),('balanced_1.0','Balanced, norm 1','s--','#666666'),('beam_one','Beam single site, norm 1','^:','#435e9e'),('aligned_4.0','Aligned, norm 4','d-.','#b54b20')]:
            hs=[1,2,5,10,20]
            ax.plot(hs,[value(horizons,code=c,arm=arm,h=str(h),metric='correct') for h in hs],style,color=color,label=name,ms=4)
        ax.set_title(title);ax.set_xlabel('Additional BP sweeps');ax.set_xticks([1,5,10,15,20])
        ax.set_ylabel('Correct class reached (%)')
    axes[2].legend(fontsize=7,loc='center right')
    for ax in axes:
        ax.set_ylim(-4,105);ax.grid(axis='y',alpha=.2);ax.spines[['top','right']].set_visible(False)
    fig.savefig(OUT/'localization-and-horizon.png',dpi=170)
if __name__=='__main__':
    main()
