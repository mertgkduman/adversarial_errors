"""Geometric exchange witnesses, label-blind probes, and candidate checks."""
import csv
import gzip
import itertools
import json
from collections import defaultdict
from pathlib import Path

import numpy as np

from report_intervention_symmetry import bits, label, Means
from study_intervention_symmetry import HORIZONS, OUT, make_code


def exchanges(name,code):
    if name=='cube':
        edges=[(v,v^(1<<a)) for v in range(8) for a in range(3) if not v&(1<<a)]
        maps=[]
        for perm in itertools.permutations(range(3)):
            for b in range(8):
                maps.append([b^sum(((v>>i)&1)<<perm[i] for i in range(3)) for v in range(8)])
    elif name in ('toric','toric-state'):
        edges=[(3*y+x,3*((y+dy)%3)+(x+dx)%3) for dx,dy in [(1,0),(0,1)] for y in range(3) for x in range(3)]
        maps=[]
        for dx,dy,ix,iy,swap in itertools.product(range(3),range(3),[1,-1],[1,-1],range(2)):
            trans=[]
            for v in range(9):
                y,x=divmod(v,3)
                if swap:
                    x,y=y,x
                trans.append((x*ix+dx)%3+3*((y*iy+dy)%3))
            maps.append(trans)
    elif name=='color':
        cols=[tuple(x) for x in code.hz.T]
        return np.array([[cols.index(tuple(col[j] for j in perm)) for col in cols]
                         for perm in itertools.permutations(range(len(code.hz)))])
    else:
        return None
    lookup={tuple(sorted(e)):i for i,e in enumerate(edges)}
    return np.array([[lookup[tuple(sorted((g[a],g[b])))] for a,b in edges] for g in maps])


def study(file,blind,geo,bell):
    meta=json.loads(Path(str(file).replace('.jsonl.gz','.json')).read_text())
    n=meta['n'];name=meta['code'];p=meta['p'];code=make_code(name);tag=(name,p)
    perms=exchanges(name,code)
    if perms is not None:
        checkset={r.tobytes() for r in code.hz}
        assert all({r.tobytes() for r in code.hz[:,perm]}==checkset for perm in perms)
    normal=0
    for row in map(json.loads,gzip.open(file,'rt')):
        w=row['population_weight']; normal+=w
        s=bits(row['syndrome'],len(code.hz))
        for alg in ('beam','asced','relay','bpgd'):
            v=row[alg]['candidate']
            if v is not None:
                assert np.array_equal((code.hz@bits(v,n))&1,s)
        if name=='bell' and p==.06:
            m=int(s.sum())
            if m:
                for tr in row['tilt']:
                    e=tr['events'][0]
                    index=np.flatnonzero(s)
                    field=np.asarray(e['offset']).reshape(6,2)
                    broken=int(np.count_nonzero(abs(field[index,0]-field[index,1])>1e-9))
                    assert e['valid']==(broken==m)
                    bell.add((m,),w/4,success=e['valid'],fraction=broken/m)
        bp=np.asarray(row['tilt_root']['posts'][-1])
        for g in row['classes']:
            words=np.stack([bits(x,n) for x in g['leaders']])
            assert np.all((words@code.hz.T)&1==s)
            weight=w*g['mass']
            if len(words)>1:
                i,j=np.triu_indices(len(words),1)
                if perms is not None:
                    grouped=np.array([np.any(np.all(words[a][perms]==words[b],axis=1)) for a,b in zip(i,j)])
                elif name=='bell':
                    grouped=np.ones(len(i),bool)
                else:
                    grouped=None
                if grouped is not None:
                    gap=abs((words@bp)[i]-(words@bp)[j])
                    assert np.all(gap[grouped]<1e-7)
                    geo.add(tag,weight,geometric=grouped.mean(),belief_split=(gap>1e-9).mean())
                    if (~grouped).any():
                        geo.add(tag,weight*(~grouped).mean(),split_if_unwitnessed=np.mean(gap[~grouped]>1e-9))
            for arm,x in row.get('blind',{}).items():
                key='gate_random' if arm.startswith('gate_random_') else arm
                sw=weight/(4 if key=='gate_random' else 1)
                for k,h in enumerate(HORIZONS):
                    valid=0<x['first']<=h
                    correct=valid and label(meta,x['candidate'])==g['label']
                    blind.add(tag+(key,h,'all_stall'),sw,valid=valid,correct=correct)
                    if len(words)>1:
                        exact=words@x['field']
                        belief=words@x['beliefs'][k]
                        blind.add(tag+(key,h,'tied_stall'),sw,valid=valid,correct=correct,
                                  cut=np.mean(abs(exact[i]-exact[j])>1e-9),
                                  belief_split=np.mean(abs(belief[i]-belief[j])>1e-9))
    assert abs(normal-1)<1e-10


def write(name,keys,agg):
    with (OUT/(name+'.csv')).open('w',newline='') as f:
        out=csv.writer(f,lineterminator="\n");out.writerow([*keys,'metric','value','denominator_mass'])
        for *group,vs,ds in agg.rows():
            for k,v in vs.items():
                out.writerow([*group,k,v,ds[k]])


def circuits():
    rows=[]
    for file in sorted(OUT.glob('circuit-*.json')):
        doc=json.loads(file.read_text());records=doc['rows']
        for r in records:
            pair=r['certified_clean_leaders'][:2]
            support=set(pair[0])|set(pair[1])
            beam=r['beam_pin'] is not None
            tilt=r['offset_gap'] is not None
            hit=len(support.intersection(r['tilt_eligible']))
            rows.append(dict(code=doc['code'],p=doc['p'],background=int(doc['background']),shot=r['shot'],
                             degree_n=doc['n_mechanisms'],beam_live=beam,beam_hit=r['pin_hits'],
                             beam_valid=r['beam_valid'],beam_correct=r['beam_correct'],tilt_live=tilt,
                             eligible_n=len(r['tilt_eligible']) if tilt else None,
                             eligible_hits=hit if tilt else None,tilt_split=abs(r['offset_gap'])>1e-9 if tilt else None,
                             tilt_valid=r['tilt_valid'],tilt_correct=r['tilt_correct'],
                             **{a+'6':(0<r['probes'][a]['first']<=6) if tilt else None for a in ('source','zero','aligned','balanced')}))
    with (OUT/'circuit.csv').open('w',newline='') as f:
        out=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator="\n");out.writeheader();out.writerows(rows)


if __name__=='__main__':
    blind,geo,bell=Means(),Means(),Means()
    for file in sorted(OUT.glob('*.jsonl.gz')):
        study(file,blind,geo,bell)
    write('blind',['code','p','arm','h','cohort'],blind)
    write('geometric',['code','p'],geo)
    write('bell-round-one',['odd_checks'],bell)
    circuits()
