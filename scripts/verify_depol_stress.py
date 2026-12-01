"""Independent replay, original Pauli syndrome, stabilizer membership and storage checks."""
import csv
import hashlib
import json
from pathlib import Path
import struct
import numpy as np
from adversarial_errors.algebra import in_row_space,pauli_syndrome
from depol_stress import (CONFIG, OUT, decode_indices, digest_s, draw, error_bytes,
                          get_code, paths, shot_key, stream_hash, syndrome_bytes)
from depol_stress_analysis import read_rows,table
from depol_stress_bp import Baselines
from depol_stress_rescue import Rescuers
from run_degeneracy_channel import syndromes


def independent(code,e,s,result):
    c,w=result
    if c is None:
        return [0,int(w)]
    assert np.array_equal(pauli_syndrome(code.pauli_checks,c),s)
    diff=e^c
    correct=in_row_space(diff & 1,code.hx) and in_row_space(diff >> 1,code.hz)
    return [2 if correct else 1,int(w)]


def main():
    files=[];examples=[];aux=[]; replay_count=0; fixed=0; baseline_runs=0; adv_runs=0
    for name in CONFIG['codes']:
        code=get_code(name)
        for p in CONFIG['rates_percent']:
            known={}
            base=Baselines(code,p/100,CONFIG['sweeps'])
            adv=Rescuers(code,p/100)
            for stream in ['train','test']+(['plant'] if p in CONFIG['plant_rates_percent'] else []):
                data_path,index_path,meta_path=paths(name,p,stream)
                meta=json.loads(meta_path.read_text()); rows=read_rows(data_path)
                assert tuple(meta['symmetric_settings'])==tuple(base.names) and len(base.names)==17
                assert len(rows)==CONFIG[stream+'_draws'] and meta['matrix']==code.matrix_hash
                blob=index_path.read_bytes();hits=list(decode_indices(blob))
                assert hits==[r['i'] for r in rows if r['hard']]
                assert hashlib.sha256(blob).hexdigest()==meta['hash_catalog']
                sha=hashlib.sha256()
                fixed_set={0}
                if hits:fixed_set.add(hits[0])
                for i,row in enumerate(rows):
                    e=draw(code,p,stream,i);s=syndromes(code,e[None,:])[0]
                    assert i==row['i'] and digest_s(s)==row['sid'] and tuple(row['bp'])==base.names
                    assert np.array_equal(pauli_syndrome(code.pauli_checks,e),s)
                    assert np.array_equal(np.unpackbits(np.frombuffer(error_bytes(e),np.uint8),bitorder='little')[:2*code.n].reshape(-1,2)@np.array([1,2]),e)
                    stream_hash(sha,i,e,s); replay_count+=1
                    # Compare validity, ignoring logical labels on physical replicates.
                    facts=tuple((v[0]!=0,v[1]) for v in row['bp'].values())
                    prev=known.setdefault(syndrome_bytes(s),facts)
                    assert prev==facts and row['hard']==all(not ok for ok,_ in facts)
                    baseline_runs+=len(facts);adv_runs+=sum(map(len,row.get('rescue',{}).values()))
                    if 'rescue' in row:
                        assert row['rescue']['SPA'][0]==row['bp']['paper-sector-spa']
                        assert row['rescue']['MS50'][0]==row['bp']['paper-sector-ms']
                    if i in fixed_set:
                        assert {m:independent(code,e,s,v) for m,v in base.run(s).items()}==row['bp']
                        if stream!='train':
                            assert {m:[independent(code,e,s,v) for v in runs] for m,runs in adv.run(s,shot_key(stream,i)).items()}==row['rescue']
                        fixed+=1
                assert sha.hexdigest()==meta['hash_draw_stream']
                h=len(hits)
                files.append(dict(code=name,p=p,stream=stream,hard=h,draws=len(rows),index_bytes=len(blob),
                                  packed_syndromes_bytes=h*((len(code.pauli_checks)+7)//8),packed_errors_bytes=h*((2*code.n+7)//8)))
                if hits:
                    row=rows[hits[0]]
                    examples.append(dict(code=name,p=p,stream=stream,index=hits[0],sid=row['sid']))
            if name not in ('bb72','bb144') or p not in [6,10]:continue
            stem=OUT/'expanded'/f'{name}-p{p:02d}'
            meta=json.loads(stem.with_suffix('.json').read_text());rows=read_rows(stem.with_suffix('.jsonl.gz'))
            blob=stem.with_suffix('.idx').read_bytes();indices=list(decode_indices(blob))
            assert indices==[r['i'] for r in rows] and hashlib.sha256(blob).hexdigest()==meta['sha256_catalog']
            assert meta['count']==CONFIG['expanded_bb_draws'][str(p)] and meta['matrix']==code.matrix_hash
            sha=hashlib.sha256(); accepted={r['i']:r for r in rows}
            for i in range(meta['count']):
                e=draw(code,p,'fresh',i);s=syndromes(code,e[None,:])[0]
                stream_hash(sha,i,e,s);replay_count+=1
                if i in accepted:
                    assert digest_s(s)==accepted[i]['sid']
                if i<2 or i in indices[:2]:
                    assert all(w is None for w,_ in base.run(s).values())==(i in accepted)
                    if i in accepted:
                        assert {m:[independent(code,e,s,v) for v in runs] for m,runs in adv.run(s,shot_key('fresh',i)).items()}==accepted[i]['rescue']
                    fixed+=1
            assert sha.hexdigest()==meta['hash_draw_stream']
            h=len(indices)
            files.append(dict(code=name,p=p,stream='fresh',hard=h,draws=meta['count'],index_bytes=len(blob),
                              packed_syndromes_bytes=h*((len(code.pauli_checks)+7)//8),packed_errors_bytes=h*((2*code.n+7)//8)))
            if h:examples.append(dict(code=name,p=p,stream='fresh',index=indices[0],sid=rows[0]['sid']))
            aux.append(meta['count'])
    table(OUT/'storage.csv',files);table(OUT/'example-seeds.csv',examples)
    out=dict(status='passed',original_and_expanded_draws_replayed=replay_count,distinct_probe_addresses=fixed,
             primary_baseline_outputs_checked=baseline_runs,primary_native_outputs_checked=adv_runs,
             expanded_draws=sum(aux),method='original symplectic syndrome, GF(2) row-space outcome replay on probes; all primary result masks and work; all catalog addresses and stream digests')
    (OUT/'verification.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)


if __name__=='__main__':
    main()
