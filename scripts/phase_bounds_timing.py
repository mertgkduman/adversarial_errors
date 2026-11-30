import gzip,json,time
from pathlib import Path
import numpy as np
from phase_natural import bounds_llr,code_named
def old(h,s,L):
 absL=np.abs(L)
 with np.errstate(divide='ignore'):
  lt=np.log(-np.expm1(-absL))-np.log1p(np.exp(-absL))
 lt=np.where(h,lt,0).sum(1)
 neg=((h@(L<0).astype('B'))^s)&1
 a=np.where(neg,-np.expm1(lt)/2,(1+np.exp(lt))/2)
 bits=-np.log2(a);used=np.zeros(len(L),bool);v=0.
 for i in np.argsort(-bits,kind='stable'):
  b=h[i].astype(bool)
  if not (used&b).any():v+=bits[i];used|=b
 return float(bits.max()),float(v)
data=[]
for name in ['cube','toric4','bb72','bb144']:
 h=code_named(name).hx
 with gzip.open(f'results/phase-consistency/natural/{name}.jsonl.gz','rt') as f:
  for row in map(json.loads,f):
   if row['early_L'] is None:continue
   s=np.unpackbits(np.frombuffer(bytes.fromhex(row['s']),np.uint8),bitorder='little')[:len(h)];L=np.array(row['early_L'])
   timings=[[],[]]
   for rep in range(5):
    for i,fn in ((0,old),(1,bounds_llr)) if rep%2==0 else ((1,bounds_llr),(0,old)):
     t=time.perf_counter_ns();v=fn(h,s,L);timings[i].append(time.perf_counter_ns()-t)
     assert np.allclose(v,old(h,s,L))
   data.append(dict(code=name,old_ns=int(np.median(timings[0])),guarded_ns=int(np.median(timings[1]))))
a=Path('results/phase-consistency/metrics/numerical-audit.json');o=json.loads(a.read_text());o['timing']={}
for code in set(d['code'] for d in data):
 z=[d for d in data if d['code']==code];o['timing'][code]=dict(cases=len(z),old_median_ns=float(np.median([d['old_ns'] for d in z])),guarded_median_ns=float(np.median([d['guarded_ns'] for d in z])))
a.write_text(json.dumps(o,indent=2)+'\n')
print(o['timing'])
