"""Replay and correct archived Beam termination reasons, checking every prior outcome."""
import gzip,json
from pathlib import Path
import numpy as np
from phase_natural import CFG,code_named,BASE
from study_degeneracy_cutoff import Runs,key

def repair(path):
    cache={};output=[];changed=0
    with gzip.open(path,'rt') as f:
        for row in map(json.loads,f):
            p=row['p'];name=row['code'];k=p,row['s']
            c=code_named(name);h=c.hx
            if k not in cache:
                engine=Runs(h,c.logical_x,p);s=np.unpackbits(np.frombuffer(bytes.fromhex(row['s']),np.uint8),bitorder='little')[:len(h)]
                b=engine.beam;b.reset(s);root=b.initial_bp();v=b.run_beam(root)
                children=[u.segment for u in v.units if u.segment is not None]
                ok=bool(root.converged or any(u.converged for u in children))
                cache[k]=dict(valid=ok,correction=key(v.candidate) if ok else None,
                    label=key((c.logical_x@v.candidate)&1) if ok else None,
                    sweeps=int(root.iterations+sum(u.iterations for u in children)),branches=len(children),
                    depth=max([0]+[len(u.fixed) for u in children]),
                    distinct_targets=len({q for u in children for q,_ in u.fixed}),
                    updates=2*(root.work.check_to_variable_updates+sum(u.work.check_to_variable_updates for u in children)),
                    termination=v.stopping_reason)
            got=cache[k];old=row['runs']['Beam'][0]
            for field in got:
                if field!='termination':
                    assert old[field]==got[field],(path.name,row['id'],p,field,old[field],got[field])
            if old['termination']!=got['termination']:changed+=1
            old['termination']=got['termination'];output.append(row)
    tmp=path.with_suffix('.repair')
    with gzip.open(tmp,'wt') as f:
        for row in output:f.write(json.dumps(row,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(path);return len(output),changed

if __name__=='__main__':
    names=CFG['small']+CFG['sampled']
    audit={name:repair(BASE/(name+'.jsonl.gz')) for name in names}
    print(json.dumps(audit,indent=2))
