"""aSCED on a phase-only full Tanner graph with finite outside priors."""
import gzip
import itertools
import json
import time
from pathlib import Path
import numpy as np
from adversarial_errors.codes import surface_code,bb_code
from trace_exact_degeneracy import CompiledAscedPaths
from run_degeneracy_channel import syndromes

OUT=Path('results/phase-consistency/interventions')
def main():
 with gzip.open(OUT/'asced-full.jsonl.gz','wt') as f:
  for name,c in [('toric3',surface_code(3)),('bb72',bb_code(72)),('bb144',bb_code(144))]:
   # aSCED's strictly positive categorical priors require a finite outside floor.
   prior=np.tile([1-3e-12,1e-12,1e-12,1e-12],(c.n,1))
   supp=np.flatnonzero(c.hz[0]);prior[supp]=[.9-2e-12,1e-12,1e-12,.1]
   decoder=CompiledAscedPaths(c,.1,priors=prior)
   for half in itertools.combinations(supp,len(supp)//2):
    e=np.zeros(c.n,np.uint8);e[list(half)]=2
    s=syndromes(c,e[None,:])[0];start=time.perf_counter();r=decoder.run(s)
    z=r['correction']
    f.write(json.dumps(dict(code=name,support=supp.tolist(),syndrome=np.packbits(s,bitorder='little').tobytes().hex(),
      valid=r['valid'],phase_only=bool(z is not None and not np.any(z&1)),
      outside_zero=bool(z is not None and not np.any(np.delete(z,supp))),
      steps=sum(x['iterations'] for x in r['events']),path_steps=[x['iterations'] for x in r['events']],
      path_valid=[x['valid'] for x in r['events']],wall_seconds=time.perf_counter()-start))+'\n')
if __name__=='__main__':main()
