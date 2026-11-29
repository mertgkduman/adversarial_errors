"""First source-configured Beam branches and PriorTilt rounds on certified DEM pairs."""
import argparse
from fractions import Fraction
from hashlib import sha256
from itertools import combinations
import json
from pathlib import Path

import numpy as np
import stim
from bp_registry.canonical.compiled import _candidate_matches
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec, indexed_uniform
from bp_registry.circuit.dem import DemBinaryModel
from bp_registry.circuit.paper_decoders import CircuitPaperDecoder, PaperDecoderSpec, segment
from study_intervention_symmetry import OUT, SEED, binary_steps, node_extrema
from trace_exact_degeneracy import convert

SOURCE=Path('../survey_bp/data/reproductions/priortilt-2611-13373')


def witnesses(model, probs, rng, count):
    """Discover local collisions and certify each accepted global within-class minimum."""
    n=len(probs)
    nd=model.table.check_count
    cols=[int.from_bytes(np.packbits(model.observable_matrix[:,i],bitorder='little').tobytes(),'little')<<nd for i in range(n)]
    incident=[[] for _ in range(nd)]
    for row,v in model.table.edges:
        cols[v]|=1<<row
        incident[row].append(v)
    lookup={v:i for i,v in enumerate(cols)}
    assert len(lookup)==n and 0 not in lookup
    odds=[Fraction.from_float(float(p))/(1-Fraction.from_float(float(p))) for p in probs]
    triple=max(odds)**3
    first={}
    collisions={}
    for row in rng.permutation(nd):
        for a,b in combinations(incident[row],2):
            sig=cols[a]^cols[b]
            if sig in lookup or sig in collisions:
                continue
            if sig not in first:
                first[sig]=(a,b)
            else:
                c,d=first[sig]
                if a!=c and b!=d and sorted((probs[a],probs[b]))==sorted((probs[c],probs[d])):
                    collisions[sig]=(a,b)
        if len(collisions)>2000:
            break
    answer=[]
    for sig in rng.permutation(list(collisions)).tolist():
        a,b=collisions[sig]
        score=odds[a]*odds[b]
        if score<=triple:
            continue
        rivals=[(v,lookup[key^sig]) for v,key in enumerate(cols) if key^sig in lookup and v<lookup[key^sig]]
        best=max(odds[x]*odds[y] for x,y in rivals)
        if best!=score:
            continue
        winners=[pair for pair in rivals if odds[pair[0]]*odds[pair[1]]==best]
        if len(winners)<2:
            continue
        answer.append((sig,winners))
        if len(answer)==count:
            break
    return answer


def analyze(name, background=False):
    p=(.005 if name=="BB144" else .002) if background else .001
    record=next(c for c in json.loads((SOURCE/'source.json').read_text())['circuits']
                if c['code']==name and c['basis']=='x' and c['p']==p)
    path=SOURCE/'circuits'/record['file']
    stim_c=stim.Circuit.from_file(str(path))
    dem=stim_c.detector_error_model()
    model=DemBinaryModel.from_dem(dem)
    probs=np.array([i.args_copy()[0] for i in dem.flattened() if i.type=='error'])
    prior=model.prior_llrs
    n=len(prior)
    degree=np.bincount(model.variables,minlength=n)
    phase=json.loads((SOURCE/'phase-schedules.json').read_text())[name][str(p)]['phases'][0]
    spec=PriorTiltSpec(initial=60,round_len=6,rounds=1,phases=(tuple(phase),))
    tilt=PriorTiltDecoder(model.table,prior,spec,SEED)
    beam=CircuitPaperDecoder(model,PaperDecoderSpec(method='beam',initial=40,per_leg=30,width=32,rounds=1))
    assert not model.syndrome_bias.any() and not model.observable_bias.any()
    rows=[]
    rng=np.random.default_rng(SEED)
    witnesses_found=witnesses(model,probs,rng,12)
    for shot,(sig,winners) in enumerate(witnesses_found * (8 if background else 1)):
        s=np.array([(sig>>i)&1 for i in range(model.table.check_count)],np.uint8)
        true_obs=np.array([(sig>>(model.table.check_count+i))&1 for i in range(len(model.observable_matrix))])
        pair=winners[:2]
        diff=np.zeros(n);diff[list(pair[0])]=-1;diff[list(pair[1])]=1
        support=np.flatnonzero(diff)
        bg=np.zeros(n,np.uint8)
        if background:
            bg=(rng.random(n)<probs).astype(np.uint8)
            bg[support]=0
            s ^= (np.add.reduceat(bg[model.variables].astype(np.int64),model.row_ptr[:-1])&1).astype(np.uint8)
            true_obs ^= (model.observable_matrix@bg)&1
        shape=np.zeros(n)
        root=segment(model.row_ptr,model.variables,prior,s,np.full(n,-1,np.int8),prior[model.variables],
                     prior,shape,40,False)
        result=beam.decode(s,shot=shot)
        selected=None
        if not root[4]:
            possible=np.r_[0,np.flatnonzero((degree>2)&(np.arange(n)!=0))]
            selected=int(possible[np.argmin(abs(root[2][possible]))])
            assert result.trace[1,1]==selected
        low=np.zeros(n);high=np.zeros(n);sums=np.zeros(n)
        for t,(old,post,cand) in enumerate(binary_steps(tilt,s,prior[model.variables],prior,60),1):
            if t>54:
                node_extrema(tilt,old,post,low,high);sums+=post
            if _candidate_matches(model.row_ptr,model.variables,cand,s):
                break
        tr=tilt.decode(s,shot=shot)
        eligible=[]; probes={}; first_offset=None
        if not _candidate_matches(model.row_ptr,model.variables,cand,s):
            pi,c1,c2,theta=phase
            ids=np.flatnonzero(sums<theta*prior)
            eligible=ids.tolist()
            off=np.zeros(n)
            for v in ids:
                off[v]=-c1*low[v] if indexed_uniform(SEED,shot,1,v)<pi else -c2*high[v]
            first_offset=float(off@diff)
            for key,field in [('zero',shape),('source',off),('aligned',diff/2),('balanced',abs(diff)/2)]:
                first=0;correct=False;gap=[];first_cand=None
                for j,(_,llr,cc) in enumerate(binary_steps(tilt,s,old,prior+field,6),1):
                    gap.append(float(llr@diff))
                    if not first and _candidate_matches(model.row_ptr,model.variables,cc,s):
                        first=j;first_cand=cc.copy()
                        correct=np.array_equal((model.observable_matrix@cc)&1,true_obs)
                probes[key]=dict(first=first,correct=bool(correct),gap=gap)
                if key=='source':
                    assert bool(first)==tr.converged and tr.iterations==60+(first or 6)
                    assert np.array_equal(first_cand if first else cc,tr.candidate)
        rows.append(dict(shot=shot,syndrome_hex=np.packbits(s,bitorder='little').tobytes().hex(),
                         observable_hex=np.packbits(true_obs,bitorder='little').tobytes().hex(),
                         certified_clean_leaders=winners,background_faults=np.flatnonzero(bg),
                         root_beam_iters=int(root[5]),root_tilt_iters=t,beam_pin=selected,
                         pin_hits=bool(selected in support) if selected is not None else None,
                         beam_valid=bool(result.converged),beam_trace=result.trace.tolist(),
                         beam_correct=bool(result.converged and np.array_equal((model.observable_matrix@result.candidate)&1,true_obs)),
                         tilt_valid=bool(tr.converged),tilt_correct=bool(tr.converged and np.array_equal((model.observable_matrix@tr.candidate)&1,true_obs)),
                         tilt_eligible=eligible,offset_gap=first_offset,probes=probes))
    if not rows:
        raise ValueError('no certified two-fault ties')
    info=dict(code=name,p=p,basis='memory_X',circuits_sha256=sha256(path.read_bytes()).hexdigest(),
              model_sha256=model.execution_sha256,n_mechanisms=n,n_detectors=model.table.check_count,seed=SEED,
              phase=phase,background=background,rows=rows)
    (OUT/(f'circuit-{name}'+('-background' if background else '')+'.json')).write_text(json.dumps(info,default=convert,indent=1)+'\n')
    print(name,len(rows),flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('code',choices=['BB144','GB102','BB70'])
    parser.add_argument('--background',action='store_true')
    args=parser.parse_args();analyze(args.code,args.background)
