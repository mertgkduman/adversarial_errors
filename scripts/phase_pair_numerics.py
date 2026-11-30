"""Check graph automorphism and stable-ordered phase SPA replay at two precisions."""
import json
from pathlib import Path
import networkx as nx
import numpy as np
from study_intervention_symmetry import make_code

OUT=Path('results/phase-consistency/interventions')
def unpack(label,n):
 return np.unpackbits(np.frombuffer(bytes.fromhex(label),np.uint8),bitorder='little')[:n]

def graph(h,s):
 g=nx.Graph()
 for i in range(h.shape[1]):g.add_node(('v',i),color='v')
 for j in range(h.shape[0]):
  g.add_node(('c',j),color='c'+str(s[j]))
  for i in np.flatnonzero(h[j]):g.add_edge(('c',j),('v',int(i)))
 return g

def run(h,s,dtype,mode):
 n=h.shape[1];ri,vi=np.nonzero(h)
 prior=np.full(n,dtype(np.log(dtype(9))),dtype=dtype)
 checks=[np.flatnonzero(ri==j) for j in range(len(s))]
 variables=[np.flatnonzero(vi==i) for i in range(n)]
 def step(old,field):
  c=np.empty(len(old),dtype=dtype)
  for j,edges in enumerate(checks):
   for e in edges:
    fs=np.tanh(old[edges[edges!=e]]/dtype(2))
    if mode=='sorted':fs=fs[np.argsort(fs)]
    product=np.prod(fs,dtype=dtype)*(-1 if s[j] else 1)
    if product>=1:product=dtype(1)-dtype('1e-10')
    if product<=-1:product=dtype(-1)+dtype('1e-10')
    c[e]=np.log1p(product)-np.log1p(-product)
  post=field.copy()
  for v,edges in enumerate(variables):
   vals=c[edges]
   if mode=='sorted':vals=np.sort(vals)
   for z in vals:post[v]+=z
  return np.clip(post[vi]-c,-25,25),post
 old=prior[vi].copy()
 for i in range(60):old,post=step(old,prior)
 rootvalid=bool(np.array_equal((h@(post<=0).astype('B'))&1,s))
 hit=[];minabs=[]
 for i in range(n):
  field=prior.copy();field[i]-=2*prior[i];state=old.copy();hits=[];mina=[]
  for t in range(12):
   state,post=step(state,field);mina.append(float(np.min(abs(post))))
   hits.append(bool(np.array_equal((h@(post<=0).astype('B'))&1,s)))
  hit.append(hits);minabs.append(mina)
 return dict(precision=np.finfo(dtype).precision,rootvalid=rootvalid,rescues=sum(any(x) for x in hit),
             hits=hit,min_abs=minabs)
def main():
 c=make_code('toric-state');h=c.hx;s1=unpack('0002',len(h));s2=unpack('0004',len(h))
 gm=nx.algorithms.isomorphism.GraphMatcher(graph(h,s1),graph(h,s2),node_match=lambda a,b:a['color']==b['color'])
 iso=gm.is_isomorphic();mapping=gm.mapping if iso else {}
 out={'graph_isomorphic':iso,'variable_map':[mapping[('v',i)][1] for i in range(c.n)] if iso else None,
      'check_map':[mapping[('c',i)][1] for i in range(len(h))] if iso else None,'matrix_hash':c.matrix_hash,'runs':{}}
 for label,s in [('0002',s1),('0004',s2)]:
  out['runs'][label]={}
  for typ in (np.float64,np.longdouble):
   for mode in ('native-order','sorted'):
    result=run(h,s,typ,mode)
    out['runs'][label][typ.__name__+'-'+mode]=result
    print(label,typ.__name__,mode,result['rootvalid'],result['rescues'],flush=True)
 (OUT/'pair-numerics.json').write_text(json.dumps(out,indent=2)+'\n')
 print('graph isomorphic',iso,flush=True)
if __name__=='__main__':main()
