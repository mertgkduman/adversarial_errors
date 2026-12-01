"""Certify screened rows and pre-specified controls from completed stress cells.

For each completed test/plant cell, audit every hard row and the first 16
non-hard rows in draw order. The control rule is fixed independently of the
certificate and decoder outcomes within the non-hard population. Pass
--streams pilot to use the same audit as a smoke test on pilot artifacts.
Each row is regenerated from its counter address, checked against its stored
syndrome digest, and its certificate independently verified. Obstruction is
sufficient, not necessary; only a valid native decision despite a matching
obstruction is a discrepancy. Duplicate syndromes are cached per cell.
"""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

from depol_stress import CONFIG, OUT, classify, decode_indices, digest_s, draw, get_code, paths
from depol_stress_symmetry import CSSSymmetry, verify_certificate
from run_degeneracy_channel import syndromes


def audit(name, percent, stream):
    rows_path, _, meta_path = paths(name, percent, stream)
    if not rows_path.exists() or not meta_path.exists():
        raise FileNotFoundError(f'incomplete cell: {name} p{percent} {stream}')
    code = get_code(name)
    meta = json.loads(meta_path.read_text())
    if meta['matrix'] != code.matrix_hash:
        raise ValueError('matrix hash mismatch')
    engine, cached, records = CSSSymmetry(code), {}, []
    baseline = None
    controls = count = 0
    with gzip.open(rows_path, 'rt') as f:
        for count, line in enumerate(f, 1):
            row = json.loads(line)
            i = row['i']
            if i != count - 1:
                raise ValueError('row indices are not consecutive')
            hard = all(v[0] == 0 for v in row['bp'].values())
            if hard != row['hard']:
                raise ValueError('hard flag contradicts baseline outcomes')
            if not hard:
                if controls >= 16:
                    continue
                controls += 1
            error = draw(code, percent, stream, i)
            syndrome = syndromes(code, error[None, :])[0]
            if digest_s(syndrome) != row['sid']:
                raise ValueError('regenerated syndrome digest mismatch')
            key = syndrome.tobytes()
            if key not in cached:
                cert = engine.certify(syndrome)
                verify_certificate(code, syndrome, cert)
                cached[key] = cert
            cert = cached[key]
            contradictions = [key for key, value in row['bp'].items() if value[0] != 0
                              and ((key.startswith('bp4-') and cert['q4_obstructed'])
                                   or (not key.startswith('bp4-') and cert['sector_obstructed']))]
            evidence = {}
            if contradictions:
                from depol_stress_bp import Baselines
                if baseline is None:
                    baseline = Baselines(code, percent / 100, CONFIG['sweeps'])
                replay = baseline.run(syndrome)
                for setting in contradictions:
                    candidate, work = replay[setting]
                    if classify(code, error, syndrome, (candidate, work)) != row['bp'][setting]:
                        raise ValueError('native discrepancy did not reproduce recorded outcome')
                    evidence[setting] = dict(family='q4' if setting.startswith('bp4-') else 'sector',
                                          candidate=candidate.tolist(), outcome=row['bp'][setting][0],
                                          sweeps=work)
            records.append(dict(i=i, sid=row['sid'], selection='hard' if hard else 'control',
                                syndrome=syndrome.tolist(), certificate=cert,
                                finite_precision_disagreements=contradictions,
                                native_disagreement_evidence=evidence))
    if count != meta['draws']:
        raise ValueError('row count differs from metadata')
    out = OUT / 'certificates'
    out.mkdir(parents=True, exist_ok=True)
    target = out / f'{name}-p{percent:02d}-{stream}.json.gz'
    tmp = target.with_suffix('.tmp')
    result = dict(format='depol-stress-symmetry-certificates-v1', code=name,
                  matrix=code.matrix_hash, p_percent=percent, stream=stream,
                  selection='all hard rows plus first 16 non-hard rows by draw index',
                  rows=len(records), unique_syndromes=len(cached), controls=controls,
                  discrepancies=sum(bool(r['finite_precision_disagreements']) for r in records),
                  q4_disagreement_rows=sum(any(x['family']=='q4' for x in r['native_disagreement_evidence'].values()) for r in records),
                  sector_disagreement_rows=sum(any(x['family']=='sector' for x in r['native_disagreement_evidence'].values()) for r in records),
                  records=records)
    with gzip.open(tmp, 'wt') as f:
        json.dump(result, f, separators=(',', ':'))
    tmp.replace(target)
    return result



def audit_expanded(name, percent):
    prefix = f'{name}-p{percent:02d}'
    path = OUT / 'expanded'
    meta = json.loads((path / (prefix + '.json')).read_text())
    data = (path / (prefix + '.idx')).read_bytes()
    if hashlib.sha256(data).hexdigest() != meta['sha256_catalog']:
        raise ValueError('expanded catalog hash mismatch')
    indices = list(decode_indices(data))
    code = get_code(name)
    if code.matrix_hash != meta['matrix'] or len(indices) != meta['hard']:
        raise ValueError('expanded matrix identity or catalog count mismatch')
    engine, cache, records = CSSSymmetry(code), {}, []
    with gzip.open(path / (prefix + '.jsonl.gz'), 'rt') as f:
        for line in f:
            row = json.loads(line)
            i = row['i']
            error = draw(code, percent, 'fresh', i)
            s = syndromes(code, error[None, :])[0]
            if digest_s(s) != row['sid']:
                raise ValueError('expanded regenerated syndrome digest mismatch')
            key = s.tobytes()
            if key not in cache:
                cert = engine.certify(s)
                verify_certificate(code, s, cert)
                cache[key] = cert
            records.append(dict(i=i, sid=row['sid'], syndrome=s.tolist(), certificate=cache[key]))
    if [r['i'] for r in records] != indices:
        raise ValueError('expanded rows do not match catalog')
    result = dict(format='depol-stress-symmetry-certificates-v1', code=name,
                  matrix=code.matrix_hash, p_percent=percent, stream='fresh',
                  selection='all cataloged hard rows', rows=len(records), unique_syndromes=len(cache),
                  q4_obstructed=sum(r['certificate']['q4_obstructed'] for r in records),
                  sector_obstructed=sum(r['certificate']['sector_obstructed'] for r in records),
                  portfolio_obstructed=sum(r['certificate']['portfolio_obstructed'] for r in records),
                  records=records)
    target = OUT / 'certificates' / (prefix + '-fresh.json.gz')
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix('.tmp')
    with gzip.open(tmp, 'wt') as f:
        json.dump(result, f, separators=(',', ':'))
    tmp.replace(target)
    return result

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--streams', nargs='+', default=['test', 'plant'], choices=['pilot','test','plant'])
    parser.add_argument('--expanded', action='store_true')
    args = parser.parse_args()
    if args.expanded:
        for name in ('bb72','bb144'):
            for p in (6,10):
                r = audit_expanded(name,p)
                print(name,p,'fresh',r['rows'],'q4',r['q4_obstructed'],
                      'sector',r['sector_obstructed'],'both',r['portfolio_obstructed'],flush=True)
        return
    for name in CONFIG['codes']:
        for p in CONFIG['rates_percent']:
            for stream in args.streams:
                if stream == 'plant' and p not in CONFIG['plant_rates_percent']:
                    continue
                row, _, meta = paths(name,p,stream)
                if not row.exists() or not meta.exists():
                    continue
                result = audit(name,p,stream)
                print(name,p,stream,result['rows'],result['unique_syndromes'],
                      'disagreements',result['discrepancies'],flush=True)


if __name__ == '__main__':
    main()
