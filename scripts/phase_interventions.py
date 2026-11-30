"""Native intervention runs and paired root score swaps on phase stabilizer modules."""
import gzip
import itertools
import json
import time
from dataclasses import replace
from pathlib import Path

import numpy as np
from adversarial_errors.codes import surface_code, bb_code
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, sweep
from study_degeneracy_cutoff import Runs, key
from study_beam_convergence import RecordedBeam

OUT=Path('results/phase-consistency/interventions')


def items():
    for name,code in [('toric3',surface_code(3)),('bb72',bb_code(72)),('bb144',bb_code(144))]:
        for row in [0,1,2,3]:
            supp=np.flatnonzero(code.hz[row])
            matrix=code.hx[:,supp];matrix=matrix[matrix.any(axis=1)]
            assert np.all(matrix.sum(axis=1)==2)
            for half in itertools.combinations(range(len(supp)),len(supp)//2):
                e=np.zeros(len(supp),np.uint8);e[list(half)]=1
                yield name,code,row,supp,matrix,e


def records(cases,cfg,mixed=False):
    """Run the paired action on inputs from either support construction."""
    p=cfg['p0'];seed=cfg['seed'];root_sweeps=cfg['root_sweeps']
    horizon=cfg['branch_horizon']
    if not cfg['horizons'] or max(cfg['horizons'])>horizon:
        raise ValueError('reported horizons must fit inside branch_horizon')
    for idx,(name,code,row,supp,h,e) in enumerate(cases):
        start=time.perf_counter();s=(h@e)&1
        engine=Runs(h,np.empty((0,len(supp)),np.uint8),p)
        # Preserve all canonical settings while honoring the configured root horizon.
        if root_sweeps!=engine.beam.config.initial_iterations:
            engine.beam=RecordedBeam(h,p,replace(engine.beam.config,initial_iterations=root_sweeps))
            d=engine.tilt
            engine.tilt=PriorTiltDecoder(d.table,d.prior,replace(d.spec,initial=root_sweeps),d.seed)
        native=engine.run(s,idx,cfg['random_seeds'])
        beam=engine.beam;beam.reset(s,record=True);root=beam.initial_bp()
        assert not root.converged
        sums=root.sum_llr
        d=engine.tilt;old=d.prior[d.variables].copy()
        c2v=np.empty(len(old));new=np.empty(len(old));post=d.prior.copy();candidate=np.zeros(len(supp),np.uint8)
        history=[]
        for _ in range(root_sweeps):
            sweep(d.rows,d.variables,len(supp),old,s,d.prior,c2v,post,candidate,new)
            old,new=new,old;history.append(post.copy())
        tilt=np.sum(history[-d.spec.round_len:],axis=0)
        eligible=np.flatnonzero(tilt<d.spec.phases[0][3]*d.prior)
        choices={'beam':int(np.argmin(abs(sums))),'signed_sum_surrogate':int(np.argmin(tilt)),
                 'random':int(np.random.default_rng(seed+idx).integers(len(supp)))}
        branches={}
        for q in range(len(supp)):
            branch=[]
            for bit in (0,1):
                v=beam._bp_segment(fixed=((q,bit),),iterations=horizon,stage_id='score-swap',
                                   warm_messages=root.edge_messages,start_posterior=beam._lift_posterior(root))
                branch.append(dict(valid=v.converged,sweeps=v.iterations,candidate=key(v.candidate),history=v.history.tolist(),
                                   edge_updates=int(v.iterations*(h.sum()-h[:,q].sum()))))
            branches[str(q)]=branch
        rec=dict(code=name,generator=row,support=supp.tolist(),syndrome=key(s),case=idx,
                 balanced_pattern=key(e),root_history=root.history.tolist(),beam_sum=sums.tolist(),
                 tilt_window=tilt.tolist(),tilt_eligible=eligible.tolist(),choices=choices,branches=branches,
                 native=native,wall_seconds=time.perf_counter()-start)
        if mixed:
            rec['active_width']=len(supp)//2
        yield rec


def run(cases,config_name,output_name,mixed=False):
    cfg=json.loads((OUT/config_name).read_text())
    destination=OUT/output_name
    temporary=destination.with_suffix('.tmp')
    with gzip.open(temporary,'wt') as dest:
        for rec in records(cases,cfg,mixed):
            dest.write(json.dumps(rec,separators=(',',':'))+'\n')
    temporary.replace(destination)


def main():
    run(items(),'config.json','cases.jsonl.gz')


if __name__=='__main__':main()
