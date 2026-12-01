"""Fixed-size independent natural BB search with exact short-circuit screening."""
import argparse
from collections import Counter
import gzip
import hashlib
import json
from pathlib import Path
import numpy as np
from depol_stress import (CONFIG, OUT, classify, digest_s, draw, encode_indices,
                          get_code, shot_key, stream_hash)
from depol_stress_bp import Baselines
from depol_stress_rescue import Rescuers
from run_degeneracy_channel import predictions, syndromes

# Each stage is a member of the same declared portfolio.
FAST = ('bp4-spa','bp4-spa-d.5','bp4-nms-a.75-d.3','sector-spa-d.5')


def screen(base, observed):
    active = np.arange(len(observed))
    hard = np.zeros(len(observed),dtype=bool)
    for name in FAST:
        if not len(active): break
        syn = observed[active]
        candidates,_ = predictions(base.graphs[name],base.code,'depolarizing',base.p,
                                   syn,base.max_iter,1,name.startswith('bp4-'))
        active = active[np.any(syndromes(base.code,candidates)!=syn,axis=1)]
    for j in active:
        hard[j] = all(word is None for word,_ in base.run(observed[j]).values())
    return hard


def run(name, percent):
    count=CONFIG['expanded_bb_draws'][str(percent)]
    code=get_code(name)
    base=Baselines(code,percent/100,CONFIG['sweeps'])
    rescue=Rescuers(code,percent/100)
    path=OUT/'expanded';path.mkdir(exist_ok=True)
    prefix=f'{name}-p{percent:02d}'
    accepted=[]; output={}; counts=Counter();digest=hashlib.sha256()
    for start in range(0,count,128):
        errors=np.stack([draw(code,percent,'fresh',i) for i in range(start,min(start+128,count))])
        observed=syndromes(code,errors)
        hard=screen(base,observed)
        for j,(e,s,flag) in enumerate(zip(errors,observed,hard,strict=True)):
            i=start+j
            stream_hash(digest,i,e,s)
            if start==0 or flag:
                full=base.run(s)
                assert flag==all(word is None for word,_ in full.values())
            if not flag:continue
            accepted.append(i)
            vals={m:[classify(code,e,s,v) for v in runs] for m,runs in
                  rescue.run(s,shot_key('fresh',i)).items()}
            output[i]=dict(i=i,sid=digest_s(s),rescue=vals)
            for m,runs in vals.items():
                for outcome,_ in runs:counts[m,outcome]+=1
    index=encode_indices(accepted)
    (path/(prefix+'.idx')).write_bytes(index)
    with gzip.open(path/(prefix+'.jsonl.gz'),'wt') as f:
        for r in output.values():f.write(json.dumps(r,separators=(',',':'))+'\n')
    meta=dict(code=name,p_percent=percent,matrix=code.matrix_hash,stream='fresh',count=count,
              seed=CONFIG['seed'],hard=len(accepted),unique_hard=len({r['sid'] for r in output.values()}),
              sha256_catalog=hashlib.sha256(index).hexdigest(),hash_draw_stream=digest.hexdigest(),
              outcomes={m:[counts[m,o] for o in range(3)] for m in sorted({m for m,o in counts})})
    (path/(prefix+'.json')).write_text(json.dumps(meta,indent=2)+'\n')
    print(name,percent,count,len(accepted),flush=True)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('code',choices=['bb72','bb144'])
    p.add_argument('percent',type=int,choices=[6,10])
    a=p.parse_args();run(a.code,a.percent)
