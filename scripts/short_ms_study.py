"""Tuning, empirical physical-error catalogs and baseline-first cascade evaluation."""
import argparse
import hashlib
import json
from fractions import Fraction
from itertools import product
from pathlib import Path
from time import perf_counter

import numpy as np

from depol_stress import (CONFIG as DRAW_CONFIG, classify, digest_s, draw, encode_indices,
                          decode_indices, shot_key, stream_hash)
from run_degeneracy_channel import syndromes
from short_ms_baseline import ShortMSBaseline
from short_ms_codes import code_named, describe_code
from short_ms_cascade import Cascade

OUT = Path(__file__).resolve().parents[1] / 'results/short-ms'
DESIGN = json.loads((OUT/'design.json').read_text())
PARAMS = [dict(family=f, normalization=a, damping=d) for f,a,d in
          product(DESIGN['families'], DESIGN['normalizations'], DESIGN['damping'])]
RATES = DESIGN['rates_percent']
METHODS = DESIGN['rescue_methods']
assert (DRAW_CONFIG['format'], DRAW_CONFIG['seed']) == (DESIGN['generator'], DESIGN['root_seed'])


def tier(code):
    return next(row for row in DESIGN['sizes'] if code.n <= row['max_n'])


def store(path, data):
    path.parent.mkdir(exist_ok=True, parents=True)
    tmp = path.with_suffix('.tmp')
    tmp.write_text(json.dumps(data, indent=2, allow_nan=False)+'\n')
    tmp.replace(path)


def read(path):
    return json.loads(path.read_text())


def cell(name,p, *, confirm=False):
    return OUT/('confirmation' if confirm else 'cells')/f'{name}-p{p:02d}'


def batch(code, p, split, *, start=None, count=None):
    if start is None: start = DESIGN[split+'_start']
    if count is None: count = tier(code)[split]
    err = np.stack([draw(code,p,split,i) for i in range(start,start+count)])
    syn = syndromes(code,err)
    digest = hashlib.sha256()
    for i,(e,s) in enumerate(zip(err,syn,strict=True),start):
        stream_hash(digest,i,e,s)
    return err,syn,digest.hexdigest()


def metrics(result,code,err):
    outcomes = result.classify(code,err)
    invalid,wrong,correct = np.bincount(outcomes,minlength=3).tolist()
    assert np.array_equal(result.valid, outcomes!=0)
    return dict(invalid=invalid,wrong=wrong,correct=correct,sweeps=int(result.work.sum()))


def select(tables):
    """Weight codes and rates equally. Use exact fractions for ties."""
    def key(i):
        correct = work = Fraction(0)
        for data in tables:
            for row in data['rates']:
                count = row['count']
                metric = row['grid'][i]
                correct += Fraction(metric['correct'],count)
                work += Fraction(metric['sweeps'],count)
        return -correct,work,i
    return min(range(len(PARAMS)),key=key)


def train(name):
    code = code_named(name)
    cap = tier(code)['cap']
    records=[]
    for p in RATES:
        e,s,digest=batch(code,p,'train')
        engine=ShortMSBaseline(code,p/100)
        obs=engine.prepare(s)
        grid=[]
        for setting in PARAMS:
            t=perf_counter()
            out=engine.run(obs,sweeps=cap,**setting)
            grid.append({**metrics(out,code,e),'seconds':perf_counter()-t})
        records.append(dict(p=p,count=len(e),stream_sha256=digest,grid=grid))
    data=dict(code=describe_code(name),cap=cap,grid_settings=PARAMS,rates=records)
    data['winner']=select([data])
    data['setting']=PARAMS[data['winner']]
    store(OUT/'train'/f'{name}.json',data)
    print('trained',name,data['setting'],flush=True)


def freeze():
    tables={name:read(OUT/'train'/f'{name}.json') for name in DESIGN['codes']}
    assert all(t['grid_settings']==PARAMS for t in tables.values())
    settings={name:dict(cap=t['cap'],matrix=t['code']['matrix_hash'],local=t['winner'],
                        leave_out=select([d for n,d in tables.items() if n!=name]))
              for name,t in tables.items()}
    store(OUT/'frozen.json',dict(pooled=select(list(tables.values())),grid=PARAMS,codes=settings))


def spec(name):
    lock=read(OUT/'frozen.json')
    code=code_named(name)
    entry=lock['codes'][name]
    assert lock['grid']==PARAMS and entry['matrix']==code.matrix_hash and tier(code)['cap']==entry['cap']
    return code,entry,lock['pooled']


def test(name,p, *, confirm=False):
    code,entry,pooled=spec(name)
    engine=ShortMSBaseline(code,p/100)
    start=DESIGN['test_start']
    count=tier(code)['test']
    if confirm:
        plan=read(OUT/'confirmation-design.json')
        if hashlib.sha256((OUT/'frozen.json').read_bytes()).hexdigest()!=plan['frozen_sha256']:
            raise ValueError('frozen settings differ from confirmation design')
        start=plan['start']
        count=plan['counts'][name][str(p)]
    e,s,digest=batch(code,p,'test',start=start,count=count)
    obs=engine.prepare(s)
    policies={'local':entry['local'],'plain_bp4':0,
              'plain_sector':PARAMS.index(dict(family='sector',normalization=1.,damping=0.)),
              'pooled':pooled,'leave_out':entry['leave_out']}
    arr={}
    elapsed={}
    cache={}
    for label,i in policies.items():
        if i not in cache:
            t=perf_counter()
            res=engine.run(obs,sweeps=entry['cap'],**PARAMS[i])
            cache[i]=(res,res.classify(code,e),perf_counter()-t)
        res,out,elapsed[label]=cache[i]
        arr[label+'_outcome']=np.asarray(out,dtype=np.uint8)
        arr[label+'_work']=np.asarray(res.work,dtype=np.int16)
    status=arr['local_outcome']
    baseline=cache[entry['local']][0]
    assert np.array_equal(baseline.valid,status!=0)
    stem=cell(name,p,confirm=confirm)
    stem.parent.mkdir(exist_ok=True,parents=True)
    idx={}
    for label,mask in [('stress',status!=2),('invalid',status==0)]:
        indices=(np.flatnonzero(mask)+start).tolist()
        blob=encode_indices(indices)
        assert list(decode_indices(blob))==indices
        stem.with_suffix('.'+label+'.idx').write_bytes(blob)
        idx[label]=dict(count=len(indices),bytes=len(blob),sha256=hashlib.sha256(blob).hexdigest())
    bad=np.flatnonzero(status==0)
    statuses=np.zeros((len(bad),len(METHODS)),dtype=np.uint8)
    work=np.zeros_like(statuses,dtype=np.int16)
    time_by_method=dict.fromkeys(METHODS,0.)
    runner=Cascade(code,p/100,seed=DESIGN['controller_seed']) if len(bad) else None
    for r,j in enumerate(bad):
        for k,m in enumerate(METHODS):
            t=perf_counter()
            candidate,cost=runner.run(m,s[j],(None,int(baseline.work[j])),
                                      shot=shot_key('test',int(j)+start),
                                      seed_index=DESIGN['controller_seed_index'])
            time_by_method[m]+=perf_counter()-t
            o,_=classify(code,e[j],s[j],(candidate,cost))
            statuses[r,k],work[r,k]=o,cost
    arr['rescue_outcome']=statuses
    arr['rescue_work']=work
    tmp=stem.with_suffix('.tmp')
    with tmp.open('wb') as f:
        np.savez_compressed(f,**arr)
    tmp.replace(stem.with_suffix('.npz'))
    store(stem.with_suffix('.json'),dict(code=name,matrix=code.matrix_hash,p=p,cap=entry['cap'],
          start=start,count=len(e),stream_sha256=digest,setting_indices=policies,
          baseline_batch_seconds=elapsed,methods=METHODS,rescue_execution_seconds=time_by_method,catalog=idx))
    print('tested',name,p,'draws',len(e),'invalid',len(bad),'wrong',int((status==1).sum()),flush=True)


class FrozenDecoder:
    """Reuse a trained graph for a stream of perfectly measured syndromes.

    Each result contains a Pauli correction (or None) and visible work/validity
    information. Hidden physical errors never enter this interface.
    """
    def __init__(self, name, percent, rescue=None):
        if rescue is not None and rescue not in METHODS:
            raise ValueError(f'unknown rescue method {rescue}')
        if not 1 <= percent < 75 or int(percent) != percent:
            raise ValueError('integer depolarizing percent must be in [1,74]')
        self.code, entry, _ = spec(name)
        self.cap = entry['cap']
        self.setting = PARAMS[entry['local']]
        self.p = percent / 100
        self.baseline = ShortMSBaseline(self.code, self.p)
        self.method = rescue
        self.rescuer = None

    def decode(self, syndrome, *, address=0):
        if not isinstance(address, (int, np.integer)) or address < 0:
            raise ValueError('the controller address must be a nonnegative integer')
        s = np.asarray(syndrome)
        result = self.baseline.run_reference(s, sweeps=self.cap, **self.setting)
        valid = bool(result.valid[0])
        work = int(result.work[0])
        called = not valid and self.method is not None
        rescue_work = 0
        candidate = result.candidate[0] if valid else None
        if called:
            if self.rescuer is None:
                self.rescuer = Cascade(self.code, self.p, seed=DESIGN['controller_seed'])
            candidate, rescue_work = self.rescuer.run(
                self.method, s, (None, work), shot=shot_key('test', int(address)),
                seed_index=DESIGN['controller_seed_index'])
        return candidate, dict(baseline_valid=valid, called=called, valid=candidate is not None,
                               baseline_sweeps=work, rescue_sweeps=rescue_work)


def one(name, p, syndrome, method=None, index=0):
    return FrozenDecoder(name, p, method).decode(syndrome, address=index)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    sub.add_parser('freeze')
    for cmd in ['train','test','confirm','list','replay','decode','sample']:
        pa=sub.add_parser(cmd)
        pa.add_argument('code',choices=DESIGN['codes'])
        if cmd!='train': pa.add_argument('percent',type=int,choices=RATES if cmd=='test' else None)
        if cmd=='list':
            pa.add_argument('--invalid-only',action='store_true')
            pa.add_argument('--confirmation',action='store_true')
        if cmd=='replay': pa.add_argument('index',type=int)
        if cmd=='decode':
            pa.add_argument('syndrome')
            pa.add_argument('--controller-address',type=int,default=0)
        if cmd in ('decode','replay'): pa.add_argument('--rescue',choices=METHODS)
        if cmd=='sample':
            pa.add_argument('--start',type=int,required=True);pa.add_argument('--count',type=int,required=True)
            pa.add_argument('--max-draws',type=int,required=True)
    args=parser.parse_args()
    if args.action=='freeze': return freeze()
    if args.action=='train': return train(args.code)
    name,p=args.code,args.percent
    if not 1<=p<75: parser.error('integer depolarizing percent must be in [1,74]')
    if args.action in ('test','confirm'):
        conf=args.action=='confirm'
        if conf and str(p) not in read(OUT/'confirmation-design.json')['counts'].get(name,{}):
            parser.error('code or rate is outside the confirmation design')
        return test(name,p,confirm=conf)
    code,entry,_=spec(name)
    if args.action=='list':
        label='invalid' if args.invalid_only else 'stress';stem=cell(name,p,confirm=args.confirmation)
        if not stem.with_suffix('.json').is_file():parser.error('no archived cell for this rate and cohort')
        data=stem.with_suffix('.'+label+'.idx').read_bytes()
        meta=read(stem.with_suffix('.json'))
        assert meta['matrix']==code.matrix_hash and hashlib.sha256(data).hexdigest()==meta['catalog'][label]['sha256']
        print(json.dumps(list(decode_indices(data))))
        return
    if args.action=='sample':
        if min(args.count,args.max_draws)<1 or args.start<0: parser.error('positive draw limits and nonnegative start required')
        engine=ShortMSBaseline(code,p/100); accepted=0
        for begin in range(args.start,args.start+args.max_draws,64):
            es=np.stack([draw(code,p,'test',i) for i in range(begin,min(begin+64,args.start+args.max_draws))])
            ss=syndromes(code,es)
            r=engine.run(ss,sweeps=entry['cap'],**PARAMS[entry['local']])
            for i,o in enumerate(r.classify(code,es),begin):
                if o!=2:
                    print(json.dumps(dict(index=i,code=name,p=p,stream='test',outcome=int(o))))
                    accepted+=1
                    if accepted==args.count:break
            if accepted==args.count:break
        print(json.dumps(dict(accepted=accepted,attempts=i+1-args.start,next_start=i+1)))
        return
    if args.action=='replay':
        if args.index<0:parser.error('index must be nonnegative')
        error=draw(code,p,'test',args.index)
        s=syndromes(code,error[None,:])[0]
    else:
        if len(args.syndrome)!=len(code.hx)+len(code.hz) or set(args.syndrome)-{'0','1'}:
            parser.error('supply one binary digit per Hx check then Hz check')
        s=np.fromiter(map(int,args.syndrome),np.uint8)
        from adversarial_errors.algebra import gf2_rank
        for h,b in ((code.hx,s[:len(code.hx)]),(code.hz,s[len(code.hx):])):
            if gf2_rank(np.column_stack([h,b]))!=gf2_rank(h):parser.error('unreachable perfect syndrome')
    address=args.index if args.action=='replay' else args.controller_address
    if address<0: parser.error('controller address must be nonnegative')
    c,stats=one(name,p,s,args.rescue,address)
    if args.action=='replay':
        final_status=classify(code,error,s,(c,0))[0]
        base_status=final_status if stats['baseline_valid'] else 0
        stats.update(index=args.index,physical_outcome=final_status,baseline_outcome=base_status,
                     stress=base_status!=2,
                     error=''.join('IXZY'[v] for v in error),syndrome=''.join(map(str,s)))
    stats.update(sid=digest_s(s),correction=None if c is None else ''.join('IXZY'[v] for v in c))
    print(json.dumps(stats))


if __name__=='__main__':
    main()
