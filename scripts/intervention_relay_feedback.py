"""Replay the first native Relay leg with frozen or exchange-invariant memory."""
import gzip
from hashlib import sha256
import json
import numpy as np
from unittest.mock import patch
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.schedules import FloodingSchedule
from adversarial_errors.degeneracy_paths import BeamPaths
from audit_intervention_symmetry import exchanges,write
from report_intervention_symmetry import bits,Means,label
from run_degeneracy_channel import key_from_bits
from study_intervention_symmetry import OUT, make_code


def replay(code,s,p,cfg,root,gamma,freeze):
    base=np.full(code.n,np.log((1-p)/p))
    effective=(1-gamma)*base+gamma*root
    ctrl=FairLegController(code.hz,s,error_rate=p,config=cfg,prior_llrs=effective if freeze else None)
    original=FloodingSchedule.sweep
    trace=[]
    def record(schedule,old,target,**kw):
        step=original(schedule,old,target,**kw)
        trace.append((kw['prior_llrs']-base,step.beliefs))
        return step
    with patch.object(FloodingSchedule,'sweep',record):
        result=ctrl._bp_segment(fixed=(),iterations=10,stage_id='leg-probe',start_posterior=root,
                 warm_messages=tuple((int(r),int(v),base[v]) for r,v in zip(*np.nonzero(code.hz))) if freeze else None,
                 relay_gamma=None if freeze else gamma)
    return trace,result


def run():
    out=Means()
    for name in ('bell','cube','toric-state','toric','bb72'):
        code=make_code(name);p=.06
        meta=json.loads((OUT/f'{name}-0.06.json').read_text())
        all_perms=exchanges(name,code)
        if all_perms is not None:
            all_perms=np.array([g for g in all_perms if np.array_equal(g[g],np.arange(code.n))])
        cfg=BeamPaths(code,p).config
        for row in map(json.loads,gzip.open(OUT/f'{name}-0.06.jsonl.gz','rt')):
            if not row['relay']['events']:
                continue
            shot=row['shot'];s=bits(row['syndrome'],len(code.hz))
            root=np.array(row['beam_root']['post'])
            material=sha256(f'{cfg.relay_seed}:symmetry:{shot}:leg:1'.encode()).digest()
            rng=np.random.Generator(np.random.PCG64(int.from_bytes(material[:16],'big')))
            gamma=rng.uniform(cfg.relay_gamma_low,cfg.relay_gamma_high,code.n)
            cached={}
            for group in row['classes']:
                if len(group['leaders'])<2:
                    continue
                a,b=[bits(x,code.n).astype(float) for x in group['leaders'][:2]]
                u=b-a
                fields={'dynamic':(gamma,False),'frozen_entry':(gamma,True)}
                g=None
                if name=='bell':
                    g=np.arange(code.n)
                    g[u!=0]^=1
                elif all_perms is not None:
                    matching=all_perms[np.all(a[all_perms]==b,axis=1)]
                    if len(matching):
                        g=matching[0]
                if g is not None:
                    assert np.allclose(root[g],root,rtol=0,atol=1e-10)
                    fields['exchange_average']=((gamma+gamma[g])/2,False)
                for arm,(gg,fr) in fields.items():
                    cache=(gg.tobytes(),fr)
                    if cache not in cached:
                        cached[cache]=replay(code,s,p,cfg,root,gg,fr)
                    tr,seg=cached[cache]
                    if arm=='dynamic':
                        ref=row['relay']['events'][0]
                        assert all(np.array_equal(x,y) and np.array_equal(bel,z) for (x,bel),y,z in
                                   zip(tr,ref['offset'],ref['beliefs']))
                        if ref['valid']:
                            assert seg.converged and len(tr)==len(ref['offset'])
                    if arm=='frozen_entry':
                        assert np.allclose(tr[0][1],row['relay']['events'][0]['beliefs'][0],rtol=0,atol=1e-12)
                    for h in (1,2,5,10):
                        cur=tr[:h]
                        field=max(abs(u@v) for v,_ in cur)
                        belief=max(abs(u@v) for _,v in cur)
                        valid=seg.converged and seg.iterations<=h
                        corrected=bool(valid and label(meta,key_from_bits(seg.candidate))==group['label'])
                        if arm=='exchange_average':
                            assert max(field,belief)<1e-7
                        for cohort in (['all','exchange'] if g is not None else ['all']):
                            out.add((name,arm,cohort,h),row['population_weight']*group['mass'],
                                    field_split=field>1e-9,belief_split=belief>1e-9,valid=valid,correct=corrected)
    write('relay-feedback',['code','arm','cohort','h'],out)


if __name__=='__main__':
    run()
