"""Aggregate exact syndrome populations and certified challenge sets separately."""
import csv
import gzip
import json
from collections import defaultdict
from itertools import combinations
from pathlib import Path
import numpy as np

from study_intervention_symmetry import OUT, HORIZONS


def bits(hexstr,n):
    return np.unpackbits(np.frombuffer(bytes.fromhex(hexstr),np.uint8),bitorder='little')[:n]


class Means:
    def __init__(self):
        self.data=defaultdict(lambda:defaultdict(lambda:[0.,0.]))
    def add(self,group,w,**values):
        for k,v in values.items():
            if v is not None:
                total=self.data[group][k]
                total[0]+=w*float(v)
                total[1]+=w
    def rows(self):
        for group,vals in self.data.items():
            yield (*group,{k:(x/y if y else None) for k,(x,y) in vals.items()},
                   {k:y for k,(x,y) in vals.items()})


def label(meta,candidate):
    if candidate is None:
        return None
    n=meta['n']
    return np.packbits((np.asarray(meta['lz'],np.uint8).reshape(meta['k'],n)@bits(candidate,n))&1,bitorder='little').tobytes().hex()


def native_events(method,run,L,leaders,i,j):
    """Each step gives a pair separation flag in the controller's local model."""
    if method=='bpgd':
        offset=np.zeros(leaders.shape[1])
    for e in run['events']:
        if method=='beam' or method=='asced':
            live=np.ones(len(leaders),dtype=bool)
            if method=='beam':
                for v,b in e['fixed']:
                    live &= leaders[:,v]==b
            else:
                for check in e['checks']:
                    parity=(leaders[:,check['support']].sum(axis=1)&1) if check['role']=='z' else 0
                    live &= parity==check['bit']
            yield live[i]!=live[j],None
        elif method=='bpgd':
            if e['applied']:
                offset[e['index']]=(25 if e['bit']==0 else -25)-L
                scores=leaders@offset
                yield abs(scores[i]-scores[j])>1e-9,None
        else:
            offsets=e['offset'] if method=='relay' else [e['offset']]*len(e['beliefs'])
            for off,post in zip(offsets,e['beliefs'],strict=True):
                scores=leaders@off
                beliefs=leaders@post
                yield abs(scores[i]-scores[j])>1e-9,abs(beliefs[i]-beliefs[j])>1e-9


def gather(file,aggregates):
    score,native,outcomes,probes,timing,mass=aggregates
    key=file.name.split('.jsonl')[0]
    meta=json.loads((OUT/(key+'.json')).read_text())
    name,p,n=meta['code'],meta['p'],meta['n']
    L=np.log((1-p)/p)
    tag=(name,p)
    for row in map(json.loads,gzip.open(file,'rt')):
        weights=row['population_weight']
        b_root=row['beam_root'];t_root=row['tilt_root']
        spins=np.asarray(t_root['posts'])
        sums=spins[-5:].sum(axis=0)
        gate=sums<2*L
        entries=[('beam',row['beam']),('asced',row['asced']),('bpgd',row['bpgd']),('relay',row['relay'])]
        entries+= [('tilt',x) for x in row['tilt']]
        fraction={m:(.25 if m=='tilt' else 1) for m,_ in entries}
        for group in row['classes']:
            leaders=np.stack([bits(x,n) for x in group['leaders']])
            m=len(leaders)
            w=weights*group['mass']
            mass.add(tag,w,tie=m>1,both_stall=not(t_root['valid'] or b_root['valid']),tilt_stall=not t_root['valid'])
            if m>1:
                i,j=np.triu_indices(m,1)
                count=leaders.sum(axis=0).astype(float)
                between=count*(m-count)/len(i)
                carries=between>0
                if not(t_root['valid'] or b_root['valid']):
                    cohort='both_stall'
                    for sname,vals in [('beam_sum',np.abs(b_root['sum'])),('terminal_abs',np.abs(b_root['post'])),
                                       ('signed_window',sums),('abs_window',abs(sums))]:
                        idx=int(np.argmin(vals))
                        coin=np.isclose(vals,vals[idx],rtol=0,atol=1e-9)
                        pos=vals[carries][:,None];neg=vals[~carries][None,:]
                        auc=None if not pos.size or not neg.size else np.mean((pos<neg-1e-9)+.5*(abs(pos-neg)<=1e-9))
                        score.add(tag+(cohort,sname),w,hit=carries[idx],pair_cut=between[idx],rank_tie_hit=carries[coin].mean(),
                                  tie_fraction=coin.mean(),auc=auc,random=carries.mean(),random_pair=between.mean())
                    score.add(tag+(cohort,'eligibility'),w,precision=carries[gate].mean() if gate.any() else None,
                              recall=gate[carries].mean(),fraction=gate.mean(),empty=not gate.any(),
                              pair_cut=between[gate].mean() if gate.any() else None,random=carries.mean(),random_pair=between.mean())
            for method,run in entries:
                v=run['candidate']
                valid=v is not None
                correct=valid and label(meta,v)==group['label']
                own=w*fraction[method]
                outcomes.add(tag+(method,'all'),own,valid=valid,correct=correct,leader=v in group['leaders'])
                if m==1:
                    continue
                outcomes.add(tag+(method,'tie'),own,valid=valid,correct=correct,leader=v in group['leaders'])
                events=list(native_events(method,run,L,leaders,i,j))
                if not events:
                    native.add(tag+(method,),own,intervened=False)
                    continue
                ever=np.zeros(len(i),bool)
                first=np.zeros(len(i))
                belief_ever=np.zeros(len(i),bool)
                for t,(cut,bc) in enumerate(events,1):
                    first[cut & ~ever]=t
                    ever |=cut
                    if bc is not None:
                        belief_ever |=bc
                    if t in (1,2,5,10):
                        timing.add(tag+(method,t),own,current=cut.mean(),ever=ever.mean(),correct=correct)
                if ever.any():
                    native.add(tag+(method,),own*ever.mean(),first_index=first[ever].mean())
                native.add(tag+(method,),own,intervened=True,first=events[0][0].mean(),ever=ever.mean(),
                           still_split=events[-1][0].mean(),belief_ever=belief_ever.mean() if method in ('tilt','relay') else None,
                           valid_given_action=valid,correct_given_action=correct)
            directions=group['probes']
            for arm,x in directions.items():
                for k,h in enumerate(HORIZONS):
                    success=0<x['first']<=h
                    base=directions['zero']
                    gain=x['belief'][k]-base['belief'][k]
                    probes.add(tag+(arm,h),w,valid=success,correct=success and x['class_hit'],
                               leader=success and x['candidate'] in group['leaders'],input_break=abs(x['input'])>1e-9,
                               belief_break=abs(x['belief'][k])>1e-9,changed=abs(gain)>1e-9,
                               response=abs(gain),projected=abs(x['input']),norm=x['norm'])


def main():
    groups=[Means() for _ in range(6)]
    for file in sorted(OUT.glob('*.jsonl.gz')):
        gather(file,groups)
    specs=[('scores',['cohort','rule']),('native',['method']),('outcomes',['method','cohort']),
           ('horizons',['arm','h']),('timing',['method','index']),('population',[])]
    for agg,(name,keys) in zip(groups,specs,strict=True):
        with (OUT/(name+'.csv')).open('w',newline='') as f:
            out=csv.writer(f,lineterminator="\n")
            out.writerow(['code','p',*keys,'metric','value','denominator_mass'])
            for *group,values,denoms in agg.rows():
                for k,v in values.items():
                    out.writerow([*group,k,v,denoms[k]])

if __name__=='__main__':
    main()
