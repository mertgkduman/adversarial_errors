"""aSCED on full-graph packed phase prefixes, with finite outside prior floor."""
import csv,gzip,json,time
from collections import defaultdict
from pathlib import Path
import numpy as np
from adversarial_errors.codes import surface_code,bb_code
from phase_native_packing import graph,representatives,P,OUT
from trace_exact_degeneracy import CompiledAscedPaths
from run_degeneracy_channel import syndromes

def main():
    configs=json.loads((OUT/'native-packing-config.json').read_text())['groups']
    codes={'toric5':surface_code(5),'bb72':bb_code(72),'bb144':bb_code(144)}
    rows=[]
    for g in configs:
        c=codes[g['code']];support=np.array(g['support']);w=g['w']
        probs=np.tile([1-3e-12,1e-12,1e-12,1e-12],(c.n,1))
        probs[support]=[1-P-2e-12,1e-12,1e-12,P]
        d=CompiledAscedPaths(c,P,priors=probs)
        e=np.zeros(c.n,np.uint8)
        for i,row in enumerate(g['generator_rows']):
            coords,a=graph(c,row)
            rep=dict(representatives(a))[g['orbit_internal_edges']]
            e[coords]=2*rep
        target=syndromes(c,e[None,:])[0]
        # Compiled graph warmup outside the measured run.
        d.run(np.zeros_like(target))
        start=time.perf_counter_ns();r=d.run(target);ns=time.perf_counter_ns()-start
        valid=bool(r['valid']);x=r['correction'] if valid else None
        correct=bool(valid and np.all((c.logical_x@((e^x)>>1))%2==0)
                     and np.all((c.logical_z@((e^x)&1))%2==0))
        support_only=bool(valid and not np.any(np.delete(x,support)))
        phase_only=bool(valid and not np.any(x&1))
        if valid:assert np.array_equal(syndromes(c,x[None,:])[0],target)
        steps=sum(v['iterations'] for v in r['events'])
        rows.append(dict(code=g['code'],M=g['M'],orbit=g['orbit_internal_edges'],
             s=np.packbits(target,bitorder='little').tobytes().hex(),
             correction_z=None if x is None else np.packbits(x>>1,bitorder='little').tobytes().hex(),
             correction_x=None if x is None else np.packbits(x&1,bitorder='little').tobytes().hex(),
             valid=valid,logical_correct=correct,phase_only=phase_only,support_only=support_only,
             sweeps=steps,updates=2*int(np.count_nonzero(d.batch.h_ext))*steps,ns=ns,cap=80,
             censored=not valid,termination=r['termination'],
             path_iterations=[v['iterations'] for v in r['events']],path_valid=[v['valid'] for v in r['events']]))
    with gzip.open(OUT/'native-packing-asced.jsonl.gz','wt') as f:
        for r in rows:f.write(json.dumps(r,separators=(',',':'))+'\n')
    fields=[k for k in rows[0] if k not in ('path_iterations','path_valid')]
    with (OUT/'native-packing-asced.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=fields);w.writeheader()
        for r in rows:w.writerow({k:r[k] for k in fields})
if __name__=='__main__':main()
