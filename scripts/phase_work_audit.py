"""Differential audit of actual per-coordinate intervention work on phase examples."""
import json,time
from pathlib import Path
import numpy as np
from bp_registry.canonical.compiled import _candidate_matches
from bp_registry.canonical.prior_tilt import sweep,indexed_uniform
from bp_registry.circuit.paper_decoders import relay
from study_intervention_symmetry import bpgd,node_extrema,offset_for
from study_degeneracy_cutoff import Runs,key
from phase_metric import code_for
from trace_exact_degeneracy import CompiledAscedPaths

OUT=Path('results/phase-consistency/work-audit')

def tilted(h,s,p,shot):
 d=Runs(h,np.empty((0,h.shape[1]),np.uint8),p).tilt
 old=d.prior[d.variables].copy();new=np.empty_like(old);c=np.empty_like(old)
 post=d.prior.copy();cand=np.zeros(h.shape[1],np.uint8)
 low=np.zeros(len(post));high=np.zeros(len(post));hist=[];events=[];steps=0
 for i in range(10):
  sweep(d.rows,d.variables,len(post),old,s,d.prior,c,post,cand,new);old,new=new,old;steps+=1
  hist.append(post.copy())
  if i>=5:node_extrema(d,old,post,low,high)
  if _candidate_matches(d.rows,d.variables,cand,s):break
 valid=bool(_candidate_matches(d.rows,d.variables,cand,s))
 for stage in range(1,9):
  if valid:break
  sums=np.sum(hist[-5:],axis=0);offset=offset_for(d,sums,low,high,shot,stage)
  eligible=np.flatnonzero(sums<2*d.prior);low=np.zeros(len(post));high=np.zeros(len(post));hist=[]
  for j in range(5):
   sweep(d.rows,d.variables,len(post),old,s,d.prior+offset,c,post,cand,new);old,new=new,old;steps+=1;hist.append(post.copy())
   node_extrema(d,old,post,low,high);valid=bool(_candidate_matches(d.rows,d.variables,cand,s))
   if valid:break
  events.append(dict(stage=stage,eligible=eligible.tolist(),modified=np.flatnonzero(offset!=0).tolist(),offset=offset.tolist(),sweeps=j+1,valid=valid))
 native=d.decode(s,shot=shot)
 assert native.iterations==steps and native.converged==valid and np.array_equal(cand,native.candidate) and np.allclose(post,native.posterior,atol=0,rtol=0)
 return dict(valid=valid,candidate=key(cand),sweeps=steps,directed_edges=2*len(old)*steps,events=events)

def relayed(h,s,p,shot):
 d=Runs(h,np.empty((0,h.shape[1]),np.uint8),p).tilt;old=d.prior[d.variables].copy()
 new=np.empty_like(old);c=np.empty_like(old);post=d.prior.copy();cand=np.zeros(len(post),np.uint8);events=[];steps=0
 for leg in range(9):
  old=d.prior[d.variables].copy()
  gamma=np.zeros(len(post)) if leg==0 else np.array([-.24+(.66-(-.24))*indexed_uniform(d.seed,shot,leg,i) for i in range(len(post))])
  ms=[];valid=False
  for j in range(10 if leg==0 else 5):
   effective=(1-gamma)*d.prior+gamma*post
   ms.append(np.flatnonzero(effective!=d.prior).tolist())
   sweep(d.rows,d.variables,len(post),old,s,effective,c,post,cand,new);old,new=new,old;steps+=1
   valid=bool(_candidate_matches(d.rows,d.variables,cand,s))
   if valid:break
  if leg==0:fallback=cand.copy();fallbackpost=post.copy()
  events.append(dict(stage=leg,gamma_nonzero=np.flatnonzero(gamma!=0).tolist(),gamma=gamma.tolist(),prior_modified_by_sweep=ms,sweeps=j+1,valid=valid))
  if valid:break
 if not valid:cand=fallback;post=fallbackpost
 native=relay(d.rows,d.variables,d.prior,s,10,5,8,0.,-.24,.66,d.seed,shot)
 if not (steps==native[3] and valid==native[2] and np.array_equal(cand,native[0]) and np.allclose(post,native[1],atol=1e-10,rtol=1e-10)):
  raise AssertionError((steps,native[3],valid,native[2],cand,native[0],post,native[1]))
 return dict(valid=valid,candidate=key(cand),sweeps=steps,directed_edges=2*len(old)*steps,events=events)

def beam_and_gd(h,s,p):
 engine=Runs(h,np.empty((0,h.shape[1]),np.uint8),p);b=engine.beam;b.reset(s,record=True)
 start=time.perf_counter_ns();root=b.initial_bp();out=b.run_beam(root);wall=time.perf_counter_ns()-start
 units=[u for u in out.units if u.segment is not None]
 events=[dict(stage=u.unit_id,parent=u.parent_id,fixed=[list(x) for x in u.segment.fixed],
              status=u.status,sweeps=u.segment.iterations,valid=u.segment.converged,
              active_edges=int(u.segment.active_edges)) for u in units]
 edges=int(root.iterations*h.sum()+sum(u.segment.iterations*u.segment.active_edges for u in units))
 beam=dict(valid=root.converged or any(u.segment.converged for u in units),candidate=key(out.candidate),
           sweeps=root.iterations+sum(u.segment.iterations for u in units),directed_edges=2*edges,events=events,wall_ns=wall)
 start=time.perf_counter_ns();gd=bpgd(engine.graph,s,p);gdwall=time.perf_counter_ns()-start
 events=[dict(stage=e['block'],modified=[int(e['index'])],bit=int(e['bit']),applied=e['applied'],
              signed_clamp_llr=(-25 if e['bit'] else 25)) for e in gd['events']]
 g=dict(valid=gd['candidate'] is not None,candidate=gd['candidate'],sweeps=gd['steps'],
        directed_edges=int(2*h.sum()*gd['steps']),events=events,wall_ns=gdwall)
 return beam,g

def main():
 OUT.mkdir(parents=True,exist_ok=True);records=[]
 for name,kind in [('toric','balanced'),('bb72','balanced'),('toric','natural'),('cube','natural')]:
  c=code_for(name);p=.1 if kind=='balanced' else .06
  if kind=='balanced':
   supp=np.flatnonzero(c.hz[0]);h=c.hx[:,supp];h=h[h.any(axis=1)];e=np.zeros(len(supp),np.uint8);e[:len(e)//2]=1
  else:
   h=c.hx;supp=np.arange(c.n);e=np.zeros(c.n,np.uint8);e[[0,2]]=1
  s=(h@e)&1;beam,gd=beam_and_gd(h,s,p)
  start=time.perf_counter_ns();pt=tilted(h,s,p,11);pt['wall_ns']=time.perf_counter_ns()-start
  start=time.perf_counter_ns();rr=relayed(h,s,p,11);rr['wall_ns']=time.perf_counter_ns()-start
  records.append(dict(code=name,kind=kind,support=supp.tolist(),syndrome=key(s),p=p,beam=beam,bpgd=gd,priortilt=pt,relay=rr))
 # aSCED runs on full phase Tanner graphs, with categorical prior floor on known-zero sites.
 c=code_for('toric');supp=np.flatnonzero(c.hz[0]);prior=np.tile([1-3e-12,1e-12,1e-12,1e-12],(c.n,1));prior[supp]=[.9-2e-12,1e-12,1e-12,.1]
 a=CompiledAscedPaths(c,.1,priors=prior);e=np.zeros(c.n,np.uint8);e[supp[:len(supp)//2]]=2
 from run_degeneracy_channel import syndromes
 s=syndromes(c,e[None,:])[0];start=time.perf_counter_ns();result=a.run(s);wall=time.perf_counter_ns()-start
 events=[dict(path=x['path_id'],virtual_constraints=x['constraints'],sweeps=x['iterations'],valid=x['valid'],extended_valid=x['extended_valid']) for x in result['events']]
 records.append(dict(code='toric',kind='balanced-full-asced',support=supp.tolist(),syndrome=key(s),p=.1,
                     asced=dict(valid=result['valid'],candidate=None if result['correction'] is None else result['correction'].tolist(),events=events,
                                sweeps=sum(x['iterations'] for x in result['events']),directed_edges=2*len(a.graph.variables)*sum(x['iterations'] for x in result['events']),wall_ns=wall)))
 for record in records:
  for method in ('priortilt','relay','bpgd','beam','asced'):
   if method not in record:continue
   data=record[method];masks=[]
   if method=='priortilt':masks=[e['modified'] for e in data['events']]
   if method=='bpgd':masks=[e['modified'] for e in data['events'] if e['applied']]
   if method=='relay':masks=[m for e in data['events'] for m in e['prior_modified_by_sweep']]
   if method=='beam':
    # Each branch extends its parent's fixed set, while sibling work is counted independently.
    for e in data['events']:
     parent=next((v for v in data['events'] if v['stage']==e['parent']),None)
     prev=set(x[0] for x in parent['fixed']) if parent else set()
     masks.append([x[0] for x in e['fixed'] if x[0] not in prev])
   flat=[v for mask in masks for v in mask]
   data['modified_coordinate_events']=len(flat);data['distinct_modified_coordinates']=len(set(flat))
   data['repeated_coordinate_events']=len(flat)-len(set(flat));data['stage_count']=len(data['events'])
 (OUT/'traces.json').write_text(json.dumps(records,indent=2)+'\n')
if __name__=='__main__':main()
