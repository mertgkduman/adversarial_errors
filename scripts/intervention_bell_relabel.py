"""Permute the labeling of each Bell syndrome before choosing balanced signs."""
import csv
import gzip
import json
from math import comb
import numpy as np
from study_intervention_symmetry import OUT, SEED, binary_steps, make_code, tilt_root
from report_intervention_symmetry import bits
from adversarial_errors.degeneracy_paths import PriorTiltPaths


def run():
    code=make_code('bell')
    d=PriorTiltPaths(code,.06,seed=SEED).decoder
    groups={m:[0,0,0,0] for m in range(1,7)}
    for row in map(json.loads,gzip.open(OUT/'bell-0.06.jsonl.gz','rt')):
        s=bits(row['syndrome'],len(code.hz))
        m=int(s.sum())
        if not m:
            continue
        state=tilt_root(d,code.hz,s)
        active=np.flatnonzero(state[1][-5:].sum(axis=0)<2*d.prior)
        indices=np.flatnonzero(s)
        for trial in range(64):
            rng=np.random.default_rng(np.random.SeedSequence([SEED,row['shot'],trial]))
            renamed=rng.permutation(active)
            field=np.zeros(code.n);field[renamed]=(-1.)**np.arange(len(active))/np.sqrt(len(active))
            # Orient equal-column pairs using only the matrix and the relabeled indices.
            structural=np.zeros(code.n)
            for i in indices:
                a,b=[q for q in renamed if code.hz[i,q]]
                structural[a]=1/np.sqrt(len(active));structural[b]=-structural[a]
            outcomes=[]
            for vector in (field,structural):
                _,_,cand=next(binary_steps(d,s,state[0],d.prior+vector,1))
                ok=np.array_equal((code.hz@cand)&1,s)
                assert ok==all(vector[2*i]*vector[2*i+1]<0 for i in indices)
                outcomes.append(int(ok))
            groups[m][0]+=1
            groups[m][1]+=outcomes[0]
            groups[m][2]+=outcomes[1]
        groups[m][3]+=1
    with (OUT/'bell-relabel.csv').open('w',newline='') as f:
        out=csv.writer(f,lineterminator="\n");out.writerow(['odd_checks','trials','index_valid','column_pair_valid','syndromes','theory_index_valid_rate'])
        for m,(a,b,c,s) in groups.items():
            out.writerow([m,a,b,c,s,2**m/comb(2*m,m)])
if __name__=='__main__':
    run()
