"""Evaluate the predeclared decoder grids on Phase 11 draws, preserving original coordinates."""
import argparse
from collections import defaultdict
from dataclasses import replace
import gzip
import json
from pathlib import Path

import numpy as np
from bp_registry.canonical.compiled import CompiledBinaryFlooding
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.circuit.paper_decoders import relay
from bp_registry.quaternary.compiled import CompiledBp4Graph
from adversarial_errors.models import CSSCode
from run_degeneracy_channel import GRID, prepared_decoder, predictions, syndromes, logical_labels
from study_degeneracy_cutoff import OUT as SOURCE, SEED, Runs, RecordedBeam, key, make_code, packing
from size_channel import get_code
from trace_exact_degeneracy import CompiledAscedPaths

OUT=Path('results/tuned-cutoff')
BEAMS={'narrow-deep':(1,8,5,1),'short-unit':(2,6,3,1),'two-results':(2,4,5,2)}
TILTS={'balanced':(.5,.5,.8,2.),'strong':(.5,1.,1.4,2.),'wide':(.25,.8,1.2,4.)}
RELAYS={'wide':(-.7,.95),'positive':(.1,.95),'negative':(-.9,.2)}
GD={'fast-most':(3,15,'most_reliable',0.),'uniform':(5,9,'uniform_random',0.),
    'gap':(5,9,'top_gap_random',1.),'fast-uniform':(3,15,'uniform_random',0.)}

def unpack(s,n):
    return np.unpackbits(np.frombuffer(bytes.fromhex(s),np.uint8),bitorder='little')[:n]

def geometry(r):
    name=r['code']
    if name=='bell3':
        h=np.repeat(np.eye(3,dtype=np.uint8),2,axis=1)
        c=CSSCode(name,h,h)
    elif name.startswith(('bb','hgp','toric4','toric5','toric7')):
        c=get_code(name)
    else:
        c=make_code(name.split('-redundant')[0])
    h,lz=c.hz,c.logical_z
    if r['kind']=='flagged':
        active=np.concatenate([np.flatnonzero(c.hx[i]) for i in r['rows']])
        h=h[:,active];h=h[h.any(axis=1)];lz=lz[:,active]
    elif name=='cube-redundant':
        h=np.vstack((h,h[0]))
    return c,h,lz

def observations(r,c,h):
    if r['kind']=='exact-pauli':
        return unpack(r['s'],len(c.hx)+len(c.hz))
    if r['code']=='cube-redundant':
        s=unpack(r['s'],len(c.hz));return np.r_[s,s[0]]
    return unpack(r['s'],len(h))

def archive_entry(r,method):
    return [[z,t] for z,_,t in r['runs'][method][:2]]

def binary(rows):
    r=rows[0];c,h,lz=geometry(r);p=r['p']
    engine=Runs(h,lz,p);d=engine.tilt
    beams={k:RecordedBeam(h,p,replace(engine.beam.config,beam_width=w,beam_rounds=depth,
            extra_iterations_per_unit=per,max_extra_units=80//per,solution_limit=lim))
           for k,(w,depth,per,lim) in BEAMS.items()}
    tilts={k:PriorTiltDecoder(d.table,d.prior,PriorTiltSpec(initial=10,round_len=5,rounds=8,phases=(phase,)),SEED)
           for k,phase in TILTS.items()}
    obs=np.stack([observations(r,c,h) for r in rows])
    unique,inv=np.unique(obs,axis=0,return_inverse=True);inv=inv.ravel()
    def record(x,v,t,s):
        assert not v or np.array_equal((h@x)&1,s)
        return [key((lz@x)&1) if v else None,int(t)]
    policies={}
    for pol in GRID:
        g=CompiledBinaryFlooding.from_check_matrix(h,rule='spa' if pol.rule=='sum_product' else 'min_sum',policy=pol.resolved(pauli=False))
        res=g.run_batch(unique,error_rate=p,max_iterations=50,workers=1)
        policies[pol.label]=[record(x,v,t,s) for x,v,t,s in zip(res.candidates,res.converged,res.iterations,unique,strict=True)]
    cache={}
    for i,(r,s) in enumerate(zip(rows,obs)):
        out={k:{'default':archive_entry(r,src)} for k,src in [('BP','SPA'),('Beam','Beam'),('PriorTilt','PriorTilt'),('Relay','Relay'),('BPGD','BPGD')]}
        out['BP']['native-ms']=archive_entry(r,'MS50')
        for k,vals in policies.items():out['BP'][k]=[vals[inv[i]]]
        if inv[i] not in cache:
            opts={}
            for k,b in beams.items():
                b.reset(s);root=b.initial_bp();res=b.run_beam(root)
                children=[u.segment for u in res.units if u.segment is not None]
                valid=root.converged or any(v.converged for v in children)
                opts[k]=[record(res.candidate,valid,root.iterations+sum(v.iterations for v in children),s)]
            cache[inv[i]]=opts
        out['Beam'].update(cache[inv[i]])
        for j in range(2):
            shot=r['id']+1000000*j
            for k,t in tilts.items():
                v=t.decode(s,shot=shot)
                out['PriorTilt'].setdefault(k,[]).append(record(v.candidate,v.converged,v.iterations,s))
            for k,(lo,hi) in RELAYS.items():
                v=relay(d.rows,d.variables,d.prior,s,10,5,8,0.,lo,hi,SEED,shot)
                out['Relay'].setdefault(k,[]).append(record(v[0],v[2],v[3],s))
            draws=np.random.default_rng([SEED,shot]).random(min(15,h.shape[1]))
            for k,(per,cap,order,gap) in GD.items():
                if order=='most_reliable' and j:continue
                n=min(cap,h.shape[1])
                v=engine.graph.run_paper_bpgd(s,error_rate=p,sweeps_per_round=per,round_limit=n,order=order,
                                               gap=gap,random_draws=draws[:n])
                out['BPGD'].setdefault(k,[]).append(record(v.candidate,v.converged,v.iterations,s))
        yield r,out

def pauli(rows):
    rows=[r for r in rows if r['kind']!='flagged' and r['code']!='cube-redundant' and
          (not r['code'].startswith('bb') or r['id']<192)]
    if not rows:return
    r=rows[0];c,h,_=geometry(r);p=r['p'];dep=r['kind']=='exact-pauli'
    channel='depolarizing' if dep else 'x_bsc'
    obs=np.stack([observations(r,c,h) for r in rows])
    if not dep:obs=np.pad(obs,((0,0),(len(c.hx),0)))
    unique,inv=np.unique(obs,axis=0,return_inverse=True);inv=inv.ravel()
    def label(x,s):
        if not np.array_equal(syndromes(c,x[None,:])[0],s):return None
        z=logical_labels(c,x[None,:])[0]
        if dep:return key(z)
        return 'Z/'+key(z) if np.any(z[:c.k]) else key(z[c.k:])
    configs={}
    for family,q in ([('BP4',True),('sector',False)] if dep else [('BP4',True)]):
        configs[family]={}
        for pol in GRID:
            g=prepared_decoder(c,channel,p,pol,q)
            xs,steps=predictions(g,c,channel,p,unique,50,1,q)
            configs[family]['default' if pol==GRID[0] else pol.label]=[
                [[label(x,s),int(t)]] for x,s,t in zip(xs,unique,steps)]
    pri=np.tile([1-p,p/3,p/3,p/3] if dep else [1-p-2e-12,p,1e-12,1e-12],(c.n,1))
    a=CompiledAscedPaths(c,p,priors=pri)
    configs['aSCED']={}
    for k,pol in [('default',None),('spa-d.5',GRID[2]),('nms-a.75',GRID[5])]:
        if pol:
            a.graph=CompiledBp4Graph.from_working_checks(a.batch.h_ext,pri,rule=pol.rule,policy=pol.resolved(pauli=True))
        vals=[]
        for s in unique:
            v=a.run(s)
            vals.append([[label(v['correction'],s) if v['valid'] else None,sum(e['iterations'] for e in v['events'])]])
        configs['aSCED'][k]=vals
    for i,r in enumerate(rows):
        out={m:{k:v[inv[i]] for k,v in vals.items()} for m,vals in configs.items()}
        if 'aSCED' in r['runs']:assert out['aSCED']['default']==archive_entry(r,'aSCED')
        if dep:
            for m in ('BP4','sector'):assert out[m]['default']==archive_entry(r,m+'-spa')
        yield r,out

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('mode',choices=['binary','pauli']);parser.add_argument('source')
    args=parser.parse_args();file=Path(args.source)
    buckets=defaultdict(list)
    with gzip.open(file,'rt') as source:
        for r in map(json.loads,source):buckets[r['code'],r['p']].append(r)
    dest=OUT/(args.mode+'-'+file.name);tmp=dest.with_suffix('.tmp')
    with gzip.open(tmp,'wt') as out:
        for rows in buckets.values():
            for r,vals in (binary if args.mode=='binary' else pauli)(rows):
                out.write(json.dumps([r['code'],r['p'],r['id'],vals],separators=(',',':'))+'\n')
    tmp.replace(dest)
