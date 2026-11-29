"""Check frozen paired outputs, population identities and certificate coverage."""
import csv
import gzip
from fractions import Fraction
from functools import reduce
from operator import xor
from hashlib import sha256
import json
import math
from pathlib import Path
import platform
import subprocess

import numba
import numpy as np
import stim
from study_intervention_symmetry import OUT
from report_intervention_symmetry import bits


def rows(path):
    with gzip.open(path,'rt') as f:
        yield from map(json.loads,f)


def verify_dem(info):
    """Independently reconstruct Stim signatures, denominator and all minimal pairs."""
    root=Path('../survey_bp/data/reproductions/priortilt-2611-13373')
    rec=next(c for c in json.loads((root/'source.json').read_text())['circuits']
             if c['code']==info['code'] and c['basis']=='x' and c['p']==info['p'])
    path=root/'circuits'/rec['file']
    assert sha256(path.read_bytes()).hexdigest()==info['circuits_sha256']
    dem=stim.Circuit.from_file(str(path)).detector_error_model()
    columns=[]
    odds=[]
    for inst in dem.flattened():
        if inst.type!='error':
            continue
        signature=0
        for target in inst.targets_copy():
            if target.is_relative_detector_id():
                signature ^= 1<<target.val
            elif target.is_logical_observable_id():
                signature ^= 1<<(dem.num_detectors+target.val)
        prob=Fraction(inst.args_copy()[0])
        columns.append(signature);odds.append(prob/(1-prob))
    index={v:i for i,v in enumerate(columns)}
    assert len(index)==len(columns)==info['n_mechanisms']
    higher=max(odds)**3
    seen=set()
    for r in info['rows']:
        leaders=sorted(tuple(sorted(x)) for x in r['certified_clean_leaders'])
        a,b=leaders[0]
        sig=columns[a]^columns[b]
        if sig not in seen:
            seen.add(sig)
            base=odds[a]*odds[b]
            assert base>higher and sig and (sig not in index or odds[index[sig]]<base)
            rivals=[(i,index[k^sig]) for i,k in enumerate(columns) if k^sig in index and i<index[k^sig]]
            assert max(odds[i]*odds[j] for i,j in rivals)==base
            assert sorted((i,j) for i,j in rivals if odds[i]*odds[j]==base)==leaders
        target=sig ^ reduce(xor,(columns[i] for i in r['background_faults']),0)
        assert (target & ((1<<dem.num_detectors)-1))==int.from_bytes(bytes.fromhex(r['syndrome_hex']),'little')
        assert (target>>dem.num_detectors)==int.from_bytes(bytes.fromhex(r['observable_hex']),'little')
    assert len(seen)==12


def verify():
    counts={}
    matched=0
    for p in (.02,.06,.10):
        state=OUT/f'toric-state-{p:.2f}.jsonl.gz'
        encoded=OUT/f'toric-{p:.2f}.jsonl.gz'
        for a,b in zip(rows(state),rows(encoded),strict=True):
            assert a['syndrome']==b['syndrome'] and math.isclose(a['population_weight'],b['population_weight'])
            for key in ('beam_root','tilt_root','beam','relay','tilt','bpgd','blind'):
                assert a[key]==b[key],(p,a['syndrome'],key)
            matched+=1
    for file in sorted(OUT.glob('*.jsonl.gz')):
        meta=json.loads(file.with_name(file.name.replace('.jsonl.gz','.json')).read_text())
        all_rows=list(rows(file))
        assert len(all_rows)==meta['syndromes'] and abs(sum(r['population_weight'] for r in all_rows)-1)<1e-10
        for r in all_rows:
            assert abs(sum(g['mass'] for g in r['classes'])-1)<1e-10
            for g in r['classes']:
                if g['probes']:
                    assert abs(g['probes']['aligned_1.0']['norm']-1)<1e-9
                    assert abs(g['probes']['balanced_1.0']['input'])<1e-9
                    assert g['probes']['aligned_1.0']['input']>0
                if meta['code']=='bb72':
                    assert len(g['leaders'])==2
            for run in r['tilt']:
                if run['candidate'] is not None:
                    assert np.array_equal((np.asarray(meta['hz'])@bits(run['candidate'],meta['n']))&1,
                                          bits(r['syndrome'],len(meta['hz'])))
        counts[file.name]=len(all_rows)
    assert sum(counts.values())==1880 and matched==768
    for file in OUT.glob('*.csv'):
        with file.open() as f:
            for r in csv.DictReader(f):
                if 'value' in r:
                    assert math.isfinite(float(r['value'])) and float(r['denominator_mass'])>0
    ccounts={}
    for file in OUT.glob('circuit-*.json'):
        info=json.loads(file.read_text());verify_dem(info)
        rr=info['rows'];ccounts[file.name]=len(rr)
        assert len(rr)==(96 if info['background'] else 12)
        for r in rr:
            pairs=r['certified_clean_leaders']
            assert len(pairs)>=2 and not set(pairs[0]).intersection(pairs[1])
            assert not set(r['background_faults']).intersection(set(pairs[0])|set(pairs[1]))
            if not info['background']:
                assert r['beam_correct'] and r['tilt_correct'] and r['beam_pin'] is None and r['offset_gap'] is None
    assert sum(ccounts.values())==324
    root=Path('../survey_bp')
    modules=['canonical/compiled.py','canonical/fair_legs.py','canonical/prior_tilt.py','canonical/schedules.py',
             'canonical/updates.py','quaternary/compiled.py','quaternary/asced.py','circuit/dem.py','circuit/paper_decoders.py']
    info=dict(syndrome_cases=counts,paired_toric_replays=matched,circuit_challenges=ccounts,
              python=platform.python_version(),numpy=np.__version__,numba=numba.__version__,stim=stim.__version__,
              survey_commit=subprocess.check_output(['git','-C',str(root),'rev-parse','HEAD'],text=True).strip(),
              survey_module_sha256={s:sha256((root/'src/bp_registry'/s).read_bytes()).hexdigest() for s in modules})
    (OUT/'verification.json').write_text(json.dumps(info,indent=2)+'\n')
    print(sum(counts.values()),matched,sum(ccounts.values()))

if __name__=='__main__':
    verify()
