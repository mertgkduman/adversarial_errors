"""Native controllers on verified disjoint balanced phase-stabilizer modules."""
import csv,gzip,itertools,json,time
from collections import defaultdict
from pathlib import Path
import numpy as np
from adversarial_errors.codes import surface_code,bb_code
from phase_structures import pack,support_stats
from bp_registry.circuit.paper_decoders import relay
from study_degeneracy_cutoff import Runs,key

OUT=Path('results/phase-consistency/interventions')
P=.1
SEED=130193
REPLICATES=16
def graph(c,row):
    x=np.flatnonzero(c.hz[row]);a=c.hx[:,x];a=a[a.any(axis=1)]
    assert np.all(a.sum(axis=1)==2)
    return x,a

def representatives(a):
    w=a.shape[1];group=defaultdict(list)
    # Number of internal edges in either half uniquely separates both graph orbits
    # for C4 and K3,3, and is invariant under taking complements.
    for pattern in itertools.combinations(range(w),w//2):
        e=np.zeros(w,'B');e[list(pattern)]=1
        v=int(np.sum((a@e)==2));group[v].append(e)
    assert len(group)==2
    return [(k,v[0]) for k,v in sorted(group.items())]

def main():
    configs=[]
    with gzip.open(OUT/'native-packing.jsonl.gz','wt') as f:
        for name,c in [('toric5',surface_code(5)),('bb72',bb_code(72)),('bb144',bb_code(144))]:
            rows=pack(c.hz,c.hx)[:4];Mmax=min(len(rows),4)
            assert Mmax>=3
            groups=[graph(c,i) for i in rows]
            spectra=[representatives(a) for _,a in groups]
            assert all([v[0] for v in x]==[v[0] for v in spectra[0]] for x in spectra)
            for orbit in range(2):
                for M in range(1,Mmax+1):
                    support=np.concatenate([x for x,_ in groups[:M]])
                    stats=support_stats(c,support);w=len(groups[0][0])
                    assert stats['nu']==M and stats['rank']==M*(w-1) and stats['correctable']
                    H=c.hx[:,support];H=H[H.any(axis=1)]
                    e=np.concatenate([spectra[j][orbit][1] for j in range(M)])
                    s=(H@e)&1;engine=Runs(H,np.empty((0,len(e)),dtype='B'),P)
                    meta=dict(code=name,M=M,w=w,orbit_internal_edges=spectra[0][orbit][0],
                              generator_rows=rows[:M],support=support.tolist(),rank=stats['rank'],
                              nu=stats['nu'],phase_logicals=stats['logicals'],s=key(s))
                    configs.append(meta)
                    # Compile each kernel outside timed calls and leave policy state freshly initialized.
                    engine.graph.run_paper_bp(s,error_rate=P,max_iterations=1)
                    engine.graph.run_paper_bpgd(s,error_rate=P,sweeps_per_round=1,round_limit=1)
                    engine.beam.reset(s);engine.beam.run_beam(engine.beam.initial_bp())
                    engine.tilt.decode(s,shot=0)
                    d=engine.tilt
                    relay(d.rows,d.variables,d.prior,s,10,5,8,0.,-.24,.66,SEED,0)
                    def put(method,seed,valid,sweeps,cap,ns,**kw):
                        assert sweeps<=cap
                        row={**meta,'method':method,'seed':seed,'valid':bool(valid),'sweeps':int(sweeps),
                             'cap':cap,'ns':ns,'rmst':int(sweeps if valid else cap),**kw}
                        f.write(json.dumps(row,separators=(',',':'))+'\n')
                    t=time.perf_counter_ns();x=engine.graph.run_paper_bp(s,error_rate=P,max_iterations=50);ns=time.perf_counter_ns()-t
                    put('SPA',None,x.converged,x.iterations,50,ns,rounds=None,updates=2*int(H.sum())*x.iterations,
                        termination='converged' if x.converged else 'iteration-cap',distinct_coordinates=0,repeated_modifications=0)
                    cap=min(9,len(e));t=time.perf_counter_ns();x=engine.graph.run_paper_bpgd(s,error_rate=P,sweeps_per_round=5,round_limit=cap);ns=time.perf_counter_ns()-t
                    put('BPGD',None,x.converged,x.iterations,cap*5,ns,rounds=x.rounds,updates=2*int(H.sum())*x.iterations,
                        termination='converged' if x.converged else 'block-cap',distinct_coordinates=x.fixations,
                        repeated_modifications=0)
                    b=engine.beam;t=time.perf_counter_ns();b.reset(s);root=b.initial_bp();x=b.run_beam(root);ns=time.perf_counter_ns()-t
                    children=[u.segment for u in x.units if u.segment is not None];valid=root.converged or any(a.converged for a in children)
                    # Every edge of the search tree applies its final pin once; siblings repeat a target.
                    actions=[set(a.fixed)-set(next((z.fixed for z in [root]+children if z.stage_id==u.parent_id),())) for u in x.units if (a:=u.segment) is not None]
                    targets=[q for group in actions for q,_ in group]
                    assert len(targets)==len(children)
                    steps=root.iterations+sum(v.iterations for v in children)
                    upd=2*(root.work.check_to_variable_updates+sum(v.work.check_to_variable_updates for v in children))
                    put('Beam',None,valid,steps,90,ns,rounds=max([0]+[len(a.fixed) for a in children]),
                        updates=upd,termination=x.stopping_reason,distinct_coordinates=len(set(targets)),
                        repeated_modifications=len(targets)-len(set(targets)),branches=len(children))
                    d=engine.tilt
                    for shot in range(REPLICATES):
                        # The same indexed policy seed is used for every M and orbit.
                        t=time.perf_counter_ns();x=d.decode(s,shot=shot);ns=time.perf_counter_ns()-t
                        put('PriorTilt',shot,x.converged,x.iterations,50,ns,rounds=len(x.trace),
                            updates=x.directed_edge_updates,termination='converged' if x.converged else 'round-cap',
                            distinct_coordinates=None,repeated_modifications=None)
                        t=time.perf_counter_ns();x=relay(d.rows,d.variables,d.prior,s,10,5,8,0.,-.24,.66,SEED,shot);ns=time.perf_counter_ns()-t
                        put('Relay',shot,x[2],x[3],50,ns,rounds=len(x[5])-1,updates=x[4],
                            termination='converged' if x[2] else 'round-cap',distinct_coordinates=None,repeated_modifications=None)
    (OUT/'native-packing-config.json').write_text(json.dumps(dict(p=P,seed=SEED,random_seeds=REPLICATES,
       orbit='number of internal edges in a balanced half, up to complement',cap_M=4,groups=configs),indent=2)+'\n')
    with gzip.open(OUT/'native-packing.jsonl.gz','rt') as f:rs=list(map(json.loads,f))
    rows=[]
    for k in sorted({(r['code'],r['orbit_internal_edges'],r['M'],r['method']) for r in rs}):
        d=[r for r in rs if (r['code'],r['orbit_internal_edges'],r['M'],r['method'])==k]
        rows.append(dict(zip(['code','orbit','M','method'],k),n=len(d),
                         success=float(np.mean([r['valid'] for r in d])),rmst=float(np.mean([r['rmst'] for r in d])),
                         censored=float(np.mean([not r['valid'] for r in d])),
                         mean_updates=float(np.mean([r['updates'] for r in d])),
                         mean_ms=float(np.mean([r['ns'] for r in d])/1e6)))
    with (OUT/'native-packing-summary.csv').open('w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
if __name__=='__main__':main()
