"""Compare rankings to exact bit marginals and probability of the physical word returned."""
import csv
import gzip
import json
import numpy as np
from audit_intervention_symmetry import write
from report_intervention_symmetry import Means, bits
from study_intervention_symmetry import OUT, make_code
from run_controller_mechanisms import exact_fibers
from run_degeneracy_channel import key_from_bits


def run():
    means=Means()
    for name in ('bell','cube','toric-state','toric','color'):
        code=make_code(name)
        fibers=exact_fibers(code)
        for file in sorted(OUT.glob(name+'-0.*.jsonl.gz')):
            meta=json.loads(file.with_name(file.name.replace('.jsonl.gz','.json')).read_text())
            p=meta['p']
            for (target,words),row in zip(fibers,map(json.loads,gzip.open(file,'rt')),strict=True):
                assert key_from_bits(target[len(code.hx):])==row['syndrome']
                weight=words.sum(axis=1).astype(int)
                masses=p**weight*(1-p)**(code.n-weight)
                mass=masses.sum()
                labels=np.array([key_from_bits(x) for x in ((words@code.logical_z.T)&1)]) if code.k else None
                marginal=(masses@words)/mass
                wcase=row['population_weight']
                assert np.isclose(wcase,mass,rtol=1e-12,atol=1e-16)
                for g in row['classes']:
                    if len(g['leaders'])<2 or row['tilt_root']['valid'] or row['beam_root']['valid']:
                        continue
                    leaders=np.stack([bits(x,code.n) for x in g['leaders']])
                    carrier=np.ptp(leaders,axis=0)>0
                    mask=(labels==g['label']) if code.k else np.ones(len(words),bool)
                    assert mask.any() and np.isclose(masses[mask].sum()/mass,g['mass'])
                    posterior=(masses[mask]@words[mask])/masses[mask].sum()
                    for source,pr in [('syndrome',marginal),('class',posterior)]:
                        uncertainty=np.abs(pr-.5)
                        top=np.isclose(uncertainty,uncertainty.min(),atol=1e-12,rtol=0)
                        means.add((name,p,source),wcase*g['mass'],top_hit=carrier[top].mean(),
                                  carrier_uncertainty=np.mean(np.minimum(pr[carrier],1-pr[carrier])))
                for method in ('beam','relay','tilt','bpgd','asced'):
                    runs=row['tilt'] if method=='tilt' else [row[method]]
                    for r in runs:
                        v=r['candidate']
                        exact=0 if v is None else float(p**int(bits(v,code.n).sum())*(1-p)**(code.n-int(bits(v,code.n).sum()))/mass)
                        means.add((name,p,method),wcase/len(runs),exact_physical=exact,optimal_physical=float(max(masses)/mass))
    write('physical',['code','p','estimator'],means)

if __name__=='__main__':
    run()
