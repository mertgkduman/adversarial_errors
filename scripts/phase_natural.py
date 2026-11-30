"""Natural phase-error trials, with native controller calls and sampled large-code diagnostics."""
from dataclasses import replace
from hashlib import sha256
import argparse
import gzip
import json
from pathlib import Path
from time import perf_counter_ns
import numpy as np
from scipy.special import expit
from scipy.stats import beta
from adversarial_errors.algebra import gf2_row_basis
from adversarial_errors.codes import surface_code,bb_code
from bp_registry.canonical.compiled import _paper_binary_sweep_into
from bp_registry.canonical.prior_tilt import PriorTiltDecoder
from bp_registry.circuit.paper_decoders import relay
from cutoff_surface import BITS,POPCOUNT,span
from phase_metric import code_for, bounds_from_logs, llr_logs
from study_degeneracy_cutoff import Runs,key,num
from study_beam_convergence import RecordedBeam
from trace_exact_degeneracy import CompiledAscedPaths

BASE=Path('results/phase-consistency/natural')
CFG=json.loads((BASE/'config.json').read_text())
def code_named(name):
    if name=='toric4':return surface_code(4)
    if name in ('bb72','bb144'):return bb_code(int(name[2:]))
    return code_for(name)

def bounds_llr(h,s,L):
    # Preserve ordinary ordering while falling back for extreme parity cancellation.
    absL=np.abs(L)
    with np.errstate(divide='ignore'):
        lt=np.log(-np.expm1(-absL))-np.log1p(np.exp(-absL))
    lt=np.where(h,lt,0).sum(1)
    neg=((h@(L<0).astype('B'))^s)&1
    a=np.where(neg,-np.expm1(lt)/2,(1+np.exp(lt))/2)
    if np.any(a<1e-12):
        return bounds_from_logs(h,s,*llr_logs(L))
    bits=-np.log2(a)
    used=np.zeros(len(L),bool);v=0.
    for i in np.argsort(-bits,kind='stable'):
        b=h[i].astype(bool)
        if not (used&b).any():v+=bits[i];used|=b
    return float(bits.max()),float(v)


def early(g,s,p):
    row,col=g.row_ptr,g.variables
    prior=np.full(g.table.variable_count,np.log((1-p)/p));old=prior[col].copy()
    new=np.empty_like(old);c=old.copy();post=prior.copy();cand=np.zeros(len(prior),'B')
    trace=[]
    for _ in range(CFG['diagnostic_iteration']):
        _paper_binary_sweep_into(row,col,prior,old,s,c,post,cand,new);old,new=new,old
        trace.append(post.copy())
    return post,cand,trace

def mc(h,s,L,rng):
    n=CFG['mc_proposals'];m=expit(-L)
    words=(rng.random((n,len(m)))<m).astype('B')
    hit=int(np.all((words@h.T)%2==s,axis=1).sum())
    lo=beta.ppf(.025,hit,n-hit+1) if hit else 0
    hi=beta.ppf(.975,hit+1,n-hit) if hit<n else 1
    return dict(proposals=n,accepted=hit,A=hit/n,A_interval=[lo,hi],
                D_ind_syndrome_bp_mc=-np.log2(hit/n) if hit else None,D_interval=[-np.log2(hi),-np.log2(lo) if lo else None])

def wl_orbit(h,s):
    # Exact permutations of check/data labels preserve this three-round graph invariant.
    colors=['q']*h.shape[1]+['c'+str(i) for i in s]
    h1,h2=[list(map(tuple,[np.flatnonzero(row)+offset for row in a])) for a,offset in [(h.T,h.shape[1]),(h,0)]]
    adj=h1+h2
    for _ in range(3):
        colors=[sha256((c+'|'+','.join(sorted(colors[j] for j in neighbors))).encode()).hexdigest()[:16] for c,neighbors in zip(colors,adj)]
    return sha256(''.join(sorted(colors)).encode()).hexdigest()[:16]

def draw_rows(c,name,p):
    if name in CFG['sampled']:
        seed=[CFG['seed'],c.n,int(100*p)]
        rng=np.random.default_rng(seed)
        for i in range(CFG['shots'][name]):
            e=(rng.random(c.n)<p).astype('B');yield i,(c.hx@e)&1,e
    else:
        basis=gf2_row_basis(c.hx.T)
        arr=np.zeros((1,len(c.hx)),'B')
        for b in basis:arr=np.concatenate((arr,arr^b))
        for i,s in enumerate(arr):yield i,s,None

def measure(c,r,a,s,p,shot):
    h=c.hx;edges=int(h.sum());full=np.r_[s,np.zeros(len(c.hz),'B')]
    cfg=CFG
    def record(x,ok,steps,B,ns,**kw):
        if ok:assert np.array_equal((h@x)&1,s)
        return dict(valid=bool(ok),label=key((c.logical_x@x)&1) if ok else None,
                    correction=key(x) if ok else None,sweeps=int(steps),cap=B,ns=int(ns),
                    stop='selected-valid' if ok else 'no-valid-at-termination',**kw)
    out={};t=perf_counter_ns();v=r.graph.run_paper_bp(s,error_rate=p,max_iterations=cfg['bp_sweeps']);ns=perf_counter_ns()-t
    out['SPA']=[record(v.candidate,v.converged,v.iterations,cfg['bp_sweeps'],ns,updates=2*edges*v.iterations)]
    limit=min(c.n,cfg['bpgd_max_rounds'])
    t=perf_counter_ns();g=r.graph.run_paper_bpgd(s,error_rate=p,sweeps_per_round=cfg['bpgd_sweeps_per_round'],round_limit=limit);ns=perf_counter_ns()-t
    out['BPGD']=[record(g.candidate,g.converged,g.iterations,limit*cfg['bpgd_sweeps_per_round'],ns,updates=2*edges*g.iterations,rounds=g.rounds,fixations=g.fixations)]
    b=r.beam;t=perf_counter_ns();b.reset(s);root=b.initial_bp();res=b.run_beam(root);ns=perf_counter_ns()-t
    children=[u.segment for u in res.units if u.segment is not None]
    ok=root.converged or any(x.converged for x in children)
    beam_cap=cfg['beam_initial']+cfg['beam_sweeps_per_node']*cfg['beam_max_extra_nodes']
    out['Beam']=[record(res.candidate,ok,root.iterations+sum(x.iterations for x in children),beam_cap,ns,branches=len(children),
                        depth=max([0]+[len(x.fixed) for x in children]),distinct_targets=len({q for x in children for q,_ in x.fixed}),
                        termination=res.stopping_reason,
                        updates=2*(root.work.check_to_variable_updates+sum(x.work.check_to_variable_updates for x in children)))]
    d=r.tilt
    for j in range(cfg['seeds_per_stochastic_policy']):
        seed=shot+j*cfg['indexed_seed_stride'];t=perf_counter_ns();v=d.decode(s,shot=seed);ns=perf_counter_ns()-t
        tilt_cap=cfg['tilt_relay_initial']+cfg['tilt_relay_per_round']*cfg['tilt_relay_rounds']
        out.setdefault('PriorTilt',[]).append(record(v.candidate,v.converged,v.iterations,tilt_cap,ns,rounds=len(v.trace),
                                            bias_updates=int(v.biased_node_updates),updates=2*edges*v.iterations))
        t=perf_counter_ns();v=relay(d.rows,d.variables,d.prior,s,cfg['tilt_relay_initial'],cfg['tilt_relay_per_round'],cfg['tilt_relay_rounds'],cfg['relay_g0'],cfg['relay_low'],cfg['relay_high'],d.seed,seed);ns=perf_counter_ns()-t
        out.setdefault('Relay',[]).append(record(v[0],v[2],v[3],tilt_cap,ns,rounds=len(v[5])-1,bias_updates=int(v[6]),updates=int(v[4])))
    t=perf_counter_ns();v=a.run(full);ns=perf_counter_ns()-t
    steps=sum(ev['iterations'] for ev in v['events'])
    x=v['correction'] if v['valid'] else None
    arow=record(x>>1 if x is not None else None,v['valid'],steps,cfg['asced_paths']*cfg['asced_sweeps_per_path'],ns,branches=cfg['asced_paths'],updates=2*int(np.count_nonzero(a.batch.h_ext))*steps)
    if x is not None and np.any((c.logical_z@(x&1))&1):arow['label']='nonzero-X/'+arow['label']
    out['aSCED']=[arow]
    return out

def execute(name,pilot=False):
    c=code_named(name);h=c.hx;cache={}
    path=BASE/(('pilot-' if pilot else '')+name+'.jsonl.gz');tmp=path.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as file:
        for p in ([.06] if pilot else CFG['rates']):
            r=Runs(h,c.logical_x,p)
            r.beam=RecordedBeam(h,p,replace(r.beam.config,initial_iterations=CFG['beam_initial'],
                extra_iterations_per_unit=CFG['beam_sweeps_per_node'],beam_width=CFG['beam_width'],
                beam_rounds=CFG['beam_depth'],max_extra_units=CFG['beam_max_extra_nodes']))
            tilt=r.tilt
            r.tilt=PriorTiltDecoder(tilt.table,tilt.prior,replace(tilt.spec,initial=CFG['tilt_relay_initial'],
                round_len=CFG['tilt_relay_per_round'],rounds=CFG['tilt_relay_rounds']),CFG['controller_seed'])
            floor=CFG['prior_floor']
            a=CompiledAscedPaths(c,p,priors=np.tile([1-p-2*floor,floor,floor,p],(c.n,1)))
            if CFG['asced_paths']!=4 or CFG['asced_sweeps_per_path']!=a.iterations:
                raise ValueError('native aSCED wrapper fixes four paths and 20 sweeps per path')
            # Warm compiled kernels outside measured calls.
            measure(c,r,a,np.zeros(len(h),'B'),p,0)
            for i,s,e in draw_rows(c,name,p):
                if pilot and i>=4:break
                t=perf_counter_ns();L,x,trace=early(r.graph,s,p);early_ns=perf_counter_ns()-t
                t=perf_counter_ns();lo,ds=bounds_llr(h,s,L);bounds_ns=perf_counter_ns()-t
                k=key(s)
                if k not in cache:cache[k]=wl_orbit(h,s)
                rec=dict(code=name,p=p,id=i,s=k,error=key(e) if e is not None else None,
                    actual=key((c.logical_x@e)&1) if e is not None else None,n=c.n,k=c.k,hash=c.matrix_hash,
                    prior=p,sw=int(s.sum()),orbit=cache[k],early_steps=CFG['diagnostic_iteration'],early_ns=early_ns,bounds_ns=bounds_ns,
                    early_residual=int(np.sum(((h@x)&1)^s)),early_uncertainty=float(np.minimum(expit(L),expit(-L)).sum()),
                    early_bp_one_check=lo,early_bp_disjoint=ds,early_L=L.tolist() if name=='toric4' or i<CFG['full_trace_per_code_rate'] else None,
                    early_trace=[z.tolist() for z in trace] if i<CFG['full_trace_per_code_rate'] else None)
                if name in ('bb72','bb144'):
                    t=perf_counter_ns()
                    rec.update(mc(h,s,L,np.random.default_rng([CFG['seed'],c.n,int(100*p),i,71])))
                    rec['mc_ns']=perf_counter_ns()-t
                rec['runs']=measure(c,r,a,s,p,i)
                file.write(json.dumps(rec,separators=(',',':'),allow_nan=False)+'\n')
    tmp.replace(path)

if __name__=='__main__':
    arg=argparse.ArgumentParser();arg.add_argument('name');arg.add_argument('--pilot',action='store_true')
    a=arg.parse_args();execute(a.name,a.pilot)
