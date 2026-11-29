"""Trace actual code-capacity controllers and paired perturbations of a stalled BP state."""
from __future__ import annotations

import argparse
import gzip
import itertools
import json
import os
import subprocess
from pathlib import Path
from unittest.mock import patch

import numpy as np

from adversarial_errors.codes import bb_code, color_code, surface_code
from adversarial_errors.degeneracy_paths import BeamPaths, PriorTiltPaths
from adversarial_errors.exact_degeneracy_cases import BinaryLowWeightIndex, collect_exact_pairs
from adversarial_errors.models import CSSCode
from bp_registry.canonical.compiled import CompiledBinaryFlooding, _paper_binary_run_priors, _paper_binary_sweep_into
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.prior_tilt import indexed_uniform, sweep
from bp_registry.canonical.schedules import FloodingSchedule
from run_controller_mechanisms import exact_fibers
from run_degeneracy_channel import key_from_bits, logical_labels, syndromes
from trace_exact_degeneracy import CompiledAscedPaths, convert

OUT = Path("results/intervention-symmetry")
SEED = 261129
HORIZONS = (1, 2, 5, 10, 20)


def make_code(name):
    if name == "bell":
        checks = np.repeat(np.eye(6, dtype=np.uint8), 2, axis=1)
        return CSSCode(name, checks, checks)
    if name == "cube":
        edges = [(v, v ^ (1 << axis)) for v in range(8) for axis in range(3) if not v & (1 << axis)]
        hx = np.asarray([[v in edge for edge in edges] for v in range(8)], dtype=np.uint8)
        hz = np.asarray([[all((v >> axis) & 1 == b for v in edge) for edge in edges]
                         for axis in range(3) for b in (0, 1)], dtype=np.uint8)
        return CSSCode(name, hx, hz)
    if name == "color":
        return color_code(3)
    if name == "bb72":
        return bb_code(72)
    toric = surface_code(3)
    if name == "toric-state":
        return CSSCode(name, np.vstack((toric.hx, toric.logical_x)), toric.hz)
    if name == "toric":
        return toric
    raise ValueError(name)


def cases(code, p, challenge):
    if challenge:
        index = BinaryLowWeightIndex(code)
        groups = {index.signature(v["first"]): [] for v in
                  collect_exact_pairs(code, count=32, seed=SEED, channel="x_bsc")}
        for a,b,c in itertools.combinations(range(code.n), 3):
            key = index.columns[a] ^ index.columns[b] ^ index.columns[c]
            if key in groups:
                word = np.zeros(code.n, dtype=np.uint8)
                word[[a,b,c]] = 1
                groups[key].append(word)
        for key, group in groups.items():
            assert len(group) >= 2 and not index.has_weight_below(key, 3)
            words = np.stack(group)
            yield syndromes(code,words[:1])[0], 1/len(groups), [(words, 1.0, None)]
        return
    for target, words in exact_fibers(code):
        weight = words.sum(axis=1).astype(int)
        mass = p**weight * (1-p)**(code.n-weight)
        labels = logical_labels(code,words)
        classes = [(np.ones(len(words), dtype=bool))] if code.k == 0 else [
            (labels == x).all(axis=1) for x in np.unique(labels,axis=0)]
        groups = []
        for mask in classes:
            w = int(weight[mask].min())
            leaders = words[mask & (weight == w)]
            groups.append((leaders, float(mass[mask].sum()/mass.sum()), float(mass[mask & (weight==w)][0]/mass.sum())))
        yield target, float(mass.sum()), groups


def binary_steps(decoder, s, old, prior, steps):
    """Independent sweep outputs; the input edge buffer is preserved for matched branches."""
    old = old.copy()
    new, c2v = np.empty_like(old), np.empty_like(old)
    post = np.empty_like(prior)
    candidate = np.zeros(len(prior),np.uint8)
    for _ in range(steps):
        sweep(decoder.rows,decoder.variables,len(prior),old,s,prior,c2v,post,candidate,new)
        old,new = new,old
        yield old,post,candidate


def node_extrema(decoder, old, post, low, high):
    np.minimum(low,post,out=low)
    np.maximum(high,post,out=high)
    np.minimum.at(low,decoder.variables,old)
    np.maximum.at(high,decoder.variables,old)


def tilt_root(d, h, s):
    post_list = []
    low, high = np.zeros_like(d.prior), np.zeros_like(d.prior)
    for i,(old,post,cand) in enumerate(binary_steps(d,s,d.prior[d.variables],d.prior,10),1):
        post_list.append(post.copy())
        if i>5:
            node_extrema(d,old,post,low,high)
        if np.array_equal((h @ cand)&1,s):
            break
    return old.copy(), np.stack(post_list), low, high, cand.copy()


def offset_for(d, sums, low, high, shot, stage):
    pi,c1,c2,theta = d.spec.phases[0]
    positive = np.array([indexed_uniform(d.seed,shot,stage,i)<pi for i in range(len(sums))])
    return np.where(sums<theta*d.prior,np.where(positive,-c1*low,-c2*high),0.)


def tilt_native(d, h, s, state, shot):
    old,posts,low,high,cand = state
    sums = posts[-5:].sum(axis=0)
    events = []
    valid = np.array_equal((h@cand)&1,s)
    steps = len(posts)
    for stage in range(1,5):
        if valid:
            break
        offset = offset_for(d,sums,low,high,shot,stage)
        hist = []
        low,high = np.zeros_like(sums),np.zeros_like(sums)
        for old,post,cand in binary_steps(d,s,old,d.prior+offset,5):
            hist.append(post.copy())
            steps += 1
            node_extrema(d,old,post,low,high)
            valid = np.array_equal((h@cand)&1,s)
            if valid:
                break
        events.append(dict(stage=stage,eligible=np.flatnonzero(sums<2*d.prior),offset=offset,
                           beliefs=hist,valid=valid,candidate=key_from_bits(cand)))
        sums=np.sum(hist,axis=0)
    actual=d.decode(s,shot=shot)
    final_post=hist[-1] if events else posts[-1]
    assert steps==actual.iterations and valid==actual.converged and np.array_equal(cand,actual.candidate)
    assert np.array_equal(final_post,actual.posterior)
    return dict(candidate=key_from_bits(cand) if valid else None,events=events,steps=steps,shot=shot)


def bpgd(graph,s,p):
    _,L=graph._inputs(s,p)
    n=graph.table.variable_count
    rounds=min(n,8)
    marked=np.full(rounds,-1,dtype=np.int64)
    cand,ok,steps,used,nfix=_paper_binary_run_priors(graph.row_ptr,graph.variables,s,np.full(n,L),
                                         5,rounds,0,0.,np.zeros(rounds),marked)
    result=graph.run_paper_bpgd(s,error_rate=p,sweeps_per_round=5,round_limit=rounds)
    assert result.converged==ok and result.iterations==steps and np.array_equal(cand,result.candidate)
    priors=np.full(n,L)
    old=priors[graph.variables].copy()
    new,c2v=np.empty_like(old),np.empty_like(old)
    post,candidate=np.empty(n),np.empty(n,np.uint8)
    events=[]
    for block in range(used):
        for _ in range(5):
            _paper_binary_sweep_into(graph.row_ptr,graph.variables,priors,old,s,c2v,post,candidate,new)
            old,new=new,old
        if block<nfix:
            q,bit=divmod(int(marked[block]),4)
            assert bit in (0,1)
            events.append(dict(block=block+1,index=q,bit=bit,applied=block+1<used,beliefs=post.copy()))
            priors[q]=25. if bit==0 else -25.
    assert np.array_equal(candidate,cand)
    return dict(candidate=key_from_bits(cand) if ok else None,events=events,steps=int(steps))


def fair_paths(code,s,p,config,shot):
    ctrl=FairLegController(code.hz,s,error_rate=p,config=config)
    root=ctrl.initial_bp()
    beam=ctrl.run_beam(root)
    bevents=[dict(stage=u.unit_id,parent=u.parent_id,fixed=u.segment.fixed,valid=u.segment.converged,
                  steps=u.segment.iterations,status=u.status,candidate=key_from_bits(u.segment.candidate))
             for u in beam.units if u.segment is not None]
    base_sweep=FloodingSchedule.sweep
    trace=[]
    def record(schedule,old,target,**kwargs):
        step=base_sweep(schedule,old,target,**kwargs)
        trace.append((kwargs['prior_llrs']-ctrl.channel_priors,step.beliefs.copy()))
        return step
    with patch.object(FloodingSchedule,'sweep',record):
        relay=ctrl.run_relay(root,sample_seed_identity=f"symmetry:{shot}")
    revents=[]
    i=0
    for unit in relay.units:
        segment=unit.segment
        if segment is None:
            continue
        part=trace[i:i+segment.iterations]
        i+=len(part)
        assert np.array_equal(segment.posterior,part[-1][1])
        revents.append(dict(stage=unit.unit_id,offset=[x[0] for x in part],beliefs=[x[1] for x in part],
                            valid=segment.converged,candidate=key_from_bits(segment.candidate)))
    assert i==len(trace)
    return (dict(sum=root.sum_llr,post=root.posterior,valid=root.converged,steps=root.iterations,
                 candidate=key_from_bits(root.candidate)),
            dict(candidate=None if beam.candidate is None else key_from_bits(beam.candidate),events=bevents),
            dict(candidate=None if relay.candidate is None else key_from_bits(relay.candidate),events=revents))


def probe(d, h, s, state, pair, field, class_z, label):
    old,root_posts=state[:2]
    a,b=pair.astype(float)
    contrast=b-a
    hit=0
    hitword=None
    trace=[]
    for t,(_,post,candidate) in enumerate(binary_steps(d,s,old,d.prior+field,max(HORIZONS)),1):
        if not hit and np.array_equal((h@candidate)&1,s):
            hit=t
            hitword=candidate.copy()
        if t in HORIZONS:
            trace.append(float(contrast@post))
    return dict(input=float(contrast@field),norm=float(np.linalg.norm(field)),belief=trace,
                root_belief=float(contrast@root_posts[-1]),first=hit,
                class_hit=bool(hit and np.array_equal((class_z@hitword)&1,label)),
                candidate=None if not hit else key_from_bits(hitword))


def probes(code,d,s,shot,state,leaders,beam_sum):
    pair=leaders[:2]
    contrast=pair[1].astype(float)-pair[0]
    length=np.linalg.norm(contrast)
    unit=contrast/length
    assert abs(unit@np.abs(unit))<1e-12
    old,posts,low,high,_=state
    sums=posts[-5:].sum(axis=0)
    native=offset_for(d,sums,low,high,shot,1)
    label=(code.logical_z@pair[0])&1
    one=np.eye(1,code.n,int(np.argmin(abs(beam_sum)))).ravel()
    signed=np.eye(1,code.n,int(np.argmin(sums))).ravel()
    directions={'zero':np.zeros(code.n),'tilt_native':native,'beam_one':one,'signed_one':signed}
    for amplitude in (.25,1.,4.):
        for name,direction in [('aligned',unit),('opposed',-unit),('balanced',abs(unit))]:
            directions[f'{name}_{amplitude}']=amplitude*direction
    return {name:probe(d,code.hz,s,state,pair,field,code.logical_z,label) for name,field in directions.items()}


def blind_directions(code,d,s,state,beam_sum,shot):
    """Syndrome-only one-round probes with equal unit norm on nonempty masks."""
    if np.array_equal((code.hz@state[-1])&1,s):
        return {}
    sums=state[1][-5:].sum(axis=0)
    eligible=np.flatnonzero(sums<2*d.prior)
    best=np.argsort(abs(np.asarray(beam_sum)),kind='stable')[:2]
    out={}
    for name,active,signs in (
        ('rank_common',best,[1,1]),('rank_contrast',best,[1,-1]),
        ('gate_common',eligible,np.ones(len(eligible))),
        ('gate_alternating',eligible,(-1.)**np.arange(len(eligible))),
        *((f'gate_random_{seed}',eligible,
           np.random.default_rng(np.random.SeedSequence([SEED,shot,seed])).choice([-1,1],len(eligible)))
          for seed in range(4))
    ):
        field=np.zeros(code.n)
        if len(active):
            field[active]=np.asarray(signs)/np.sqrt(len(active))
        trajectory=[]
        first=0
        first_word=None
        for t,(_,post,cand) in enumerate(binary_steps(d,s,state[0],d.prior+field,max(HORIZONS)),1):
            if not first and np.array_equal((code.hz@cand)&1,s):
                first=t
                first_word=key_from_bits(cand)
            if t in HORIZONS:
                trajectory.append(post.copy())
        out[name]=dict(field=field,beliefs=trajectory,first=first,candidate=first_word)
    return out


def execute(name,p):
    code=make_code(name)
    ctrl=PriorTiltPaths(code,p,seed=SEED)
    graph=CompiledBinaryFlooding.from_check_matrix(code.hz)
    cfg=BeamPaths(code,p).config
    priors=np.tile([1-p-2e-12,p,1e-12,1e-12],(code.n,1))
    asced=CompiledAscedPaths(code,p,priors=priors)
    dest=OUT/f'{name}-{p:.2f}.jsonl.gz'
    temp=dest.with_suffix('.tmp')
    count=0
    total=0
    with gzip.open(temp,'wt',compresslevel=3) as out:
        for shot,(target,prob,groups) in enumerate(cases(code,p,name=='bb72')):
            s=target[len(code.hx):]
            root,beam,relay=fair_paths(code,s,p,cfg,shot)
            state=tilt_root(ctrl.decoder,code.hz,s)
            stopped=np.array_equal((code.hz@state[-1])&1,s)
            tilt=[tilt_native(ctrl.decoder,code.hz,s,state,shot+k*100000) for k in range(4)]
            gd=bpgd(graph,s,p)
            ar=asced.run(target)
            ac=dict(candidate=key_from_bits(ar['correction']) if ar['valid'] else None,events=[
                dict(path=e['path_id'],checks=e['constraints'],valid=e['valid'],extended=e['extended_valid'],
                     x=key_from_bits(e['candidate']&1),z=key_from_bits(e['candidate']>>1),steps=e['iterations'])
                for e in ar['events']])
            # Every returned correction in this suite must lie in the declared X sector.
            if ar['valid']:
                assert not np.any(ar['correction']>>1)
            classes=[]
            for leaders,cmass,rep_mass in groups:
                assert np.all(syndromes(code,leaders)==target) and np.all(logical_labels(code,leaders)==logical_labels(code,leaders[:1]))
                measured=probes(code,ctrl.decoder,s,shot,state,leaders,root['sum']) if len(leaders)>1 and not stopped else {}
                classes.append(dict(label=key_from_bits((code.logical_z@leaders[0])&1),mass=cmass,
                                    leader_mass=rep_mass,leaders=[key_from_bits(x) for x in leaders],probes=measured))
            row=dict(shot=shot,syndrome=key_from_bits(s),population_weight=prob,classes=classes,
                     beam_root=root,tilt_root=dict(posts=state[1],valid=stopped,low=state[2],high=state[3]),
                     beam=beam,relay=relay,tilt=tilt,bpgd=gd,asced=ac,
                     blind=blind_directions(code,ctrl.decoder,s,state,root['sum'],shot))
            out.write(json.dumps(row,default=convert,separators=(',',':'),allow_nan=False)+'\n')
            count+=1
            total+=prob
    assert abs(total-1)<1e-10
    os.replace(temp,dest)
    info=dict(code=name,n=code.n,k=code.k,rank_x=code.rank_x,rank_z=code.rank_z,hash=code.matrix_hash,
              hx=code.hx,hz=code.hz,lz=code.logical_z,p=p,seed=SEED,syndromes=count,
              population='certified challenge classes' if name=='bb72' else 'exhaustive IID X',
              survey_commit=subprocess.check_output(['git','-C','../survey_bp','rev-parse','HEAD'],text=True).strip(),
              horizons=HORIZONS,beam=vars(cfg) if hasattr(cfg,'__dict__') else cfg.as_evidence())
    (OUT/f'{name}-{p:.2f}.json').write_text(json.dumps(info,default=convert,indent=2)+'\n')
    print(name,p,count,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('code',choices=['bell','cube','toric-state','toric','color','bb72'])
    parser.add_argument('--p',type=float,default=.06)
    args=parser.parse_args()
    execute(args.code,args.p)
