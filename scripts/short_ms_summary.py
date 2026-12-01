"""Summarize held-out pairs with capped failures, including bypassed baseline work."""
import csv
from pathlib import Path
from math import sqrt

import numpy as np
from scipy.stats import binomtest
from short_ms_study import DESIGN, METHODS, OUT, PARAMS, read


def emit(name,rows):
    with (OUT/name).open('w',newline='') as f:
        w=csv.DictWriter(f,rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def wilson(h,n):
    if n==0:return None,None
    z=1.959963984540054
    mid=(h+z*z/2)/(n+z*z)
    side=z*sqrt(h*(n-h)/n+z*z/4)/(n+z*z)
    return max(0,mid-side),min(1,mid+side)


def main():
    lock=read(OUT/'frozen.json')
    choices=[]
    for name in DESIGN['codes']:
        tr=read(OUT/'train'/f'{name}.json')
        ent=lock['codes'][name]
        v=tr['code']
        choices.append(dict(code=name,n=v['n'],k=v['k'],distance=v.get('distance') or str(v.get('distance_bounds')),
                            cap=tr['cap'],**tr['setting'],local_grid=ent['local'],pooled_grid=lock['pooled'],
                            leave_out_grid=ent['leave_out'],train_draws=sum(r['count'] for r in tr['rates']),
                            hash=v['matrix_hash']))
    emit('settings.csv',choices)
    cells=[];rescues=[];paired=[]
    for group,folder in [('primary','cells'),('confirmation','confirmation')]:
        for meta in sorted((OUT/folder).glob('*.json')):
            m=read(meta)
            with np.load(meta.with_suffix('.npz'),allow_pickle=False) as arr:
                status=arr['local_outcome'];n=len(status)
                inv,wrong,ok=np.bincount(status,minlength=3).tolist()
                work=int(arr['local_work'].sum())
                ident=dict(cohort=group,code=m['code'],p=m['p'],draws=n)
                st=n-ok
                lo,hi=wilson(st,n)
                cells.append(dict(**ident,cap=m['cap'],invalid=inv,wrong=wrong,correct=ok,stress=st,
                                  stress_rate=st/n,ci95_lo=lo,ci95_hi=hi,call_fraction=inv/n,
                                  saved_rescue_calls=n-inv,mean_baseline_sweeps=work/n))
                for label in m['setting_indices']:
                    if label=='local':continue
                    comp=arr[label+'_outcome']
                    wins=int(np.sum((status==2)&(comp!=2)))
                    losses=int(np.sum((status!=2)&(comp==2)))
                    paired.append(dict(**ident,comparison=label,correct_local=ok,correct_comparator=int(sum(comp==2)),
                                       tuned_only=wins,comparator_only=losses,gain=(wins-losses)/n,
                                       mcnemar_exact_p=binomtest(wins,wins+losses).pvalue if wins+losses else 1.,
                                       mean_sweeps_comparator=float(arr[label+'_work'].mean())))
                assert arr['rescue_outcome'].shape==(inv,len(METHODS))
                for j,method in enumerate(METHODS):
                    out=arr['rescue_outcome'][:,j]
                    residual,new_wrong,new_ok=np.bincount(out,minlength=3).tolist()
                    assert inv==residual+new_wrong+new_ok
                    l,h=wilson(new_ok,n)
                    rescues.append(dict(**ident,method=method,baseline_correct=ok,baseline_wrong=wrong,called=inv,
                                        still_invalid=residual,new_wrong=new_wrong,new_correct=new_ok,
                                        final_wrong=wrong+new_wrong,final_correct=ok+new_ok,
                                        final_fer=(st-new_ok)/n,absolute_gain=new_ok/n,gain_ci95_lo=l,gain_ci95_hi=h,
                                        corrected_among_stress=new_ok/st if st else None,corrected_among_calls=new_ok/inv if inv else None,
                                        rescue_sweeps=int(arr['rescue_work'][:,j].sum()),mean_total_sweeps=(work+int(arr['rescue_work'][:,j].sum()))/n))
    emit('cells.csv',cells);emit('paired-controls.csv',paired);emit('cascades.csv',rescues)


if __name__=='__main__':main()
