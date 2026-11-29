"""Paired first-split Beam controls with the original masked-graph warm start."""
import csv
import gzip
import json
from pathlib import Path
import numpy as np
from bp_registry.canonical.fair_legs import FairLegController
from adversarial_errors.degeneracy_paths import BeamPaths
from report_intervention_symmetry import bits, Means, label
from study_intervention_symmetry import OUT, SEED, make_code, HORIZONS
from run_degeneracy_channel import key_from_bits
from audit_intervention_symmetry import write


def run():
    out=Means()
    with gzip.open(OUT/'pin-branches.csv.gz','wt',newline='') as f:
        records=csv.writer(f); records.writerow(['code','syndrome','qubit','bit','sweeps','matched','candidate'])
        for name in ('bell','cube','toric-state','toric','bb72','color'):
            code=make_code(name);p=.06
            meta=json.loads((OUT/f'{name}-0.06.json').read_text())
            for row in map(json.loads,gzip.open(OUT/f'{name}-0.06.jsonl.gz','rt')):
                if row['beam_root']['valid'] or row['tilt_root']['valid']:
                    continue
                h=code.hz;s=bits(row['syndrome'],len(h))
                fair=FairLegController(h,s,error_rate=p,config=BeamPaths(code,p).config)
                root=fair.initial_bp();assert np.array_equal(root.sum_llr,row['beam_root']['sum'])
                options={}
                for g in row['classes']:
                    if len(g['leaders'])<2:
                        continue
                    leaders=np.stack([bits(v,code.n) for v in g['leaders']])
                    n1=leaders.sum(axis=0);sep=n1*(len(leaders)-n1)
                    signed=np.sum(row['tilt_root']['posts'][-5:],axis=0)
                    choices={'beam_sum':root.next_variable,'signed_window':np.argmin(signed),
                             'terminal_abs':np.argmin(abs(root.posterior)),'oracle':np.argmax(sep),
                             'random':np.random.default_rng(np.random.SeedSequence([SEED,row['shot']])).integers(code.n)}
                    for arm,raw in choices.items():
                        q=int(raw)
                        if q not in options:
                            opts=[]
                            for bit in (0,1):
                                segment=fair._bp_segment(fixed=((q,bit),),iterations=20,stage_id='paired-pin',
                                      warm_messages=root.edge_messages,start_posterior=fair._lift_posterior(root))
                                opts.append(segment)
                                records.writerow([name,row['syndrome'],q,bit,segment.iterations,int(segment.converged),key_from_bits(segment.candidate)])
                            options[q]=opts
                        for horizon in HORIZONS:
                            hits=[v for v in options[q] if v.converged and v.iterations<=horizon]
                            best=min(hits,key=lambda v:(v.candidate.sum(),v.fixed)) if hits else None
                            selected=key_from_bits(best.candidate) if hits else None
                            out.add((name,p,arm,horizon),row['population_weight']*g['mass'],
                                    valid=bool(hits),correct=bool(hits and label(meta,selected)==g['label']),
                                    leader=selected in g['leaders'],both=len(hits)==2,
                                    work=sum(min(horizon,v.iterations)*int(h.sum()-h[:,q].sum()) for v in options[q]))
    write('pin-horizons',['code','p','arm','h'],out)

if __name__=='__main__':
    run()
