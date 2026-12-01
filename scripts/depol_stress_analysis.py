"""Evaluate the frozen depolarizing syndrome screen and paired rescue policies."""
from collections import defaultdict
from pathlib import Path
import csv
import gzip
import json
import math
import statistics
from depol_stress import CONFIG, OUT, paths

GROUPS = ('inside', 'outside', 'all', 'bp4_spa_failed_but_outside')


def read_rows(path):
    with gzip.open(path, 'rt') as f:
        return [json.loads(line) for line in f]


def band(sid):
    return int(sid[:8],16) % 4


def tune(rows):
    names = [name for name in rows[0]['bp'] if name != 'sector-mixed']
    families = {'tuned-bp4': [k for k in names if k.startswith('bp4-')],
                'tuned-sectors': [k for k in names if not k.startswith('bp4-')],
                'tuned-any': names}
    def rank(name):
        vals = [r['bp'][name] for r in rows]
        return (sum(o == 0 for o, _ in vals), sum(w for _,w in vals), names.index(name))
    return {family:min(options,key=rank) for family,options in families.items()}


def wilson(hits,n):
    if n == 0: return None,None
    z=1.959963984540054
    p=hits/n
    center=(p+z*z/(2*n))/(1+z*z/n)
    delta=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0,center-delta),min(1,center+delta)


def table(path, rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f, fieldnames=rows[0], lineterminator='\n')
        w.writeheader();w.writerows(rows)


def summarize():
    mass=[]; outcomes=[]; choices=[]; by_method=[]
    for name in CONFIG['codes']:
        for p in CONFIG['rates_percent']:
            train=read_rows(paths(name,p,'train')[0])
            fit=tune(train)
            by_fold={f:tune([r for r in train if band(r['sid'])!=f]) for f in range(4)
                     if any(band(r['sid'])!=f for r in train)}
            choices.extend(dict(code=name,p=p,scope='full_train',family=k,setting=v,
                                train_n=len(train)) for k,v in fit.items())
            for fold,params in by_fold.items():
                choices.extend(dict(code=name,p=p,scope=f'exclude_fold_{fold}',family=k,setting=v,
                                    train_n=sum(band(r['sid'])!=fold for r in train)) for k,v in params.items())
            for stream in ['test']+(['plant'] if p in CONFIG['plant_rates_percent'] else []):
                d=read_rows(paths(name,p,stream)[0]); n=len(d)
                cell=dict(code=name,p=p,stream=stream)
                hard=[r for r in d if r['hard']]
                low,high=wilson(len(hard),n)
                mass.append(dict(**cell,draws=n,unique=len(set(r['sid'] for r in d)),hard=len(hard),
                    unique_hard=len(set(r['sid'] for r in hard)),fraction=len(hard)/n,ci_lo=low,ci_hi=high,
                    bp4_spa_invalid=sum(r['bp']['bp4-spa'][0]==0 for r in d),
                    train_seen_test=sum(r['sid'] in {z['sid'] for z in train} for r in d)))
                grouped=defaultdict(list)
                for r in d:
                    groups=['all','inside' if r['hard'] else 'outside']
                    if not r['hard'] and r['bp']['bp4-spa'][0]==0:
                        groups.append('bp4_spa_failed_but_outside')
                    methods={m:[v] for m,v in r['bp'].items()}
                    methods.update(r['rescue'])
                    methods.update({family:[r['bp'][model]] for family,model in fit.items()})
                    fold=band(r['sid'])
                    if fold in by_fold:
                        methods.update({family+'-grouped':[r['bp'][model]] for family,model in by_fold[fold].items()})
                    for m,runs in methods.items():
                        if not runs: continue
                        for group in groups:
                            grouped[group,m].append(runs)
                for (group,m),draws in grouped.items():
                    num=len(draws); reps=len(draws[0])
                    assert all(len(a)==reps for a in draws)
                    nvalid=sum(o>0 for a in draws for o,_ in a)
                    correct=sum(o==2 for a in draws for o,_ in a)
                    valid_rates=[sum(o>0 for o,_ in a)/reps for a in draws]
                    corr_rates=[sum(o==2 for o,_ in a)/reps for a in draws]
                    row=dict(**cell,group=group,method=m,draws=num,seeds_per_draw=reps,
                        invalid=num*reps-nvalid,wrong=nvalid-correct,correct=correct,
                        valid_rate=nvalid/(num*reps),correct_rate=correct/(num*reps),
                        valid_draw_se=statistics.stdev(valid_rates)/math.sqrt(num) if num>1 else None,
                        correct_draw_se=statistics.stdev(corr_rates)/math.sqrt(num) if num>1 else None,
                        mean_executed_sweeps=sum(w for a in draws for _,w in a)/(num*reps))
                    outcomes.append(row)
                for group in ['inside','outside']:
                    selected = hard if group=='inside' else [r for r in d if not r['hard']]
                    for r in selected:
                        # Fixed deterministic first-valid ordering can be used without truth.
                        for seed in range(4):
                            used=0;status=0;choice='none'
                            for method in ('BPGD','Beam','aSCED','Relay','PriorTilt'):
                                runs=r['rescue'].get(method,[])
                                if not runs:continue
                                o,w=runs[seed%len(runs)];used+=w
                                if o:
                                    status=o;choice=method;break
                            by_method.append(dict(**cell,group=group,i=r['i'],seed=seed,method=choice,outcome=status,sweeps=used))
    table(OUT/'mass.csv',mass);table(OUT/'outcomes.csv',outcomes);table(OUT/'tuning.csv',choices)
    summary=[]
    grouped=defaultdict(list)
    for row in by_method:grouped[row['code'],row['p'],row['stream'],row['group']].append(row)
    for (code,p,stream,group),rows in grouped.items():
        summary.append(dict(code=code,p=p,stream=stream,group=group,draws=len(rows)//4,
                            invalid=sum(r['outcome']==0 for r in rows),wrong=sum(r['outcome']==1 for r in rows),
                            correct=sum(r['outcome']==2 for r in rows),seeds_per_draw=4,
                            valid_rate=sum(r['outcome']>0 for r in rows)/len(rows),
                            correct_rate=sum(r['outcome']==2 for r in rows)/len(rows),
                            mean_summed_sweeps=sum(r['sweeps'] for r in rows)/len(rows)))
    table(OUT/'rescue-cascade.csv',summary)


if __name__=='__main__':
    summarize()
