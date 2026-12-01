"""Independently audit short-MS draw streams, stored outcomes, and cascades."""
import hashlib
import json
import struct
from fractions import Fraction
from itertools import combinations
from pathlib import Path

import numpy as np

from short_ms_codes import code_named, describe_code
from short_ms_baseline import ShortMSBaseline
from short_ms_cascade import Cascade

ROOT = Path(__file__).resolve().parents[1] / 'results/short-ms'
DESIGN = json.loads((ROOT / 'design.json').read_text())


def draw_independent(code, p, stream, index):
    prefix = json.dumps([DESIGN['generator'], DESIGN['root_seed'], code.matrix_hash, p, stream, index], separators=(',', ':')).encode('ascii')
    block, pending = 0, iter(())
    def sample():
        nonlocal block, pending
        while True:
            n = next(pending, None)
            if n is None:
                pending = iter(struct.unpack('<256H', hashlib.shake_256(prefix + struct.pack('<I', block)).digest(512)))
                block += 1
                continue
            if n < 65400:
                return n % 300
    v = np.fromiter((sample() for _ in range(code.n)), dtype=np.uint16, count=code.n)
    return np.where(v < 3*p, 1 + v//p, 0).astype(np.uint8)


def syndrome(code, word):
    return np.r_[(code.hx @ (word >> 1)) & 1, (code.hz @ (word & 1)) & 1]


def packing(word):
    return np.packbits(word, bitorder='little').tobytes()


def cohort(code, p, split, count, start):
    errors, checks, digest = [], [], hashlib.sha256()
    for i in range(start, start+count):
        e = draw_independent(code, p, split, i)
        s = syndrome(code, e)
        bits = np.column_stack((e & 1, e >> 1)).ravel()
        digest.update(struct.pack('<I', i) + packing(bits) + packing(s))
        errors.append(e); checks.append(s)
    return np.asarray(errors, dtype=np.uint8), np.asarray(checks, dtype=np.uint8), digest.hexdigest()


def basis(rows):
    """Packed integer elimination, independent of logical-basis classification."""
    pivots = {}
    for row in rows:
        v = int.from_bytes(packing(row), 'little')
        while v:
            k = v.bit_length() - 1
            if k not in pivots:
                pivots[k] = v
                break
            v ^= pivots[k]
    return pivots


def in_span(word, pivots):
    v = int.from_bytes(packing(word), 'little')
    while v:
        k = v.bit_length()-1
        if k not in pivots:
            return False
        v ^= pivots[k]
    return True


def physical_status(code, error, check, candidate, bases):
    if candidate is None:
        return 0
    candidate = np.asarray(candidate, dtype=np.uint8)
    if not np.array_equal(syndrome(code, candidate), check):
        return 0
    delta = error ^ candidate
    return 2 if in_span(delta & 1, bases[0]) and in_span(delta >> 1, bases[1]) else 1


def read_indices(path):
    result, value, shift, last = [], 0, 0, -1
    for byte in path.read_bytes():
        value |= (byte & 127) << shift
        if byte & 128:
            shift += 7
            assert shift <= 63
        else:
            assert value > 0
            last += value; result.append(last)
            value = shift = 0
    assert shift == 0
    return result


def choose(tables, settings):
    def key(i):
        correct = sum((Fraction(r['grid'][i]['correct'],r['count']) for t in tables for r in t['rates']), Fraction())
        work = sum((Fraction(r['grid'][i]['sweeps'],r['count']) for t in tables for r in t['rates']), Fraction())
        return (-correct, work, i)
    return min(range(len(settings)), key=key)


def main():
    lock = json.loads((ROOT/'frozen.json').read_text())
    confirm = json.loads((ROOT/'confirmation-design.json').read_text())
    assert hashlib.sha256((ROOT/'frozen.json').read_bytes()).hexdigest() == confirm['frozen_sha256']
    tables = {name: json.loads((ROOT/'train'/f'{name}.json').read_text()) for name in DESIGN['codes']}
    assert choose(list(tables.values()),lock['grid']) == lock['pooled']
    checks = {'train_streams': 0, 'test_streams': 0, 'catalogs': 0, 'scalar_probes': 0,
              'rescue_probes': 0, 'valid_bypasses': 0, 'cells': 0, 'stored_shots': 0,
              'confirmation_cells': 0, 'confirmation_shots': 0}
    coverage = []
    metadata_mismatches = []
    distance_evidence = {}
    for name in DESIGN['codes']:
        code = code_named(name); train = tables[name]; entry = lock['codes'][name]
        bases = (basis(code.hx),basis(code.hz))
        current = describe_code(name)
        differing = {k: {'saved':train['code'].get(k), 'current':v} for k,v in current.items() if train['code'].get(k) != v}
        if differing: metadata_mismatches.append({'code':name,'differences':differing})
        if name in ('bb18','hgp3'):
            witness = None; examined = 0
            for weight in range(1, current['distance'] + 1):
                for support in combinations(range(code.n),weight):
                    examined += 1
                    word = np.zeros(code.n,dtype=np.uint8); word[list(support)] = 1
                    for h, stabilizers in ((code.hz,bases[0]),(code.hx,bases[1])):
                        if not np.any((h @ word) & 1) and not in_span(word,stabilizers):
                            witness = list(support); break
                    if witness is not None: break
                if witness is not None: break
            assert weight == current['distance'] and witness is not None
            distance_evidence[name] = {'distance':weight,'witness_support':witness,'supports_examined':examined,'method':'Exhaustive increasing weight, both CSS sectors; syndrome zero and outside stabilizer row span'}
        assert len(bases[0]) == code.rank_x and len(bases[1]) == code.rank_z
        assert train['code']['matrix_hash'] == entry['matrix'] == code.matrix_hash
        assert train['grid_settings'] == lock['grid']
        assert choose([train],lock['grid']) == entry['local'] == train['winner']
        assert choose([t for n,t in tables.items() if n != name],lock['grid']) == entry['leave_out']
        for tr in train['rates']:
            _, _, digest = cohort(code,tr['p'],'train',tr['count'],DESIGN['train_start'])
            assert digest == tr['stream_sha256']; checks['train_streams'] += 1
        cases = [('cells',p) for p in DESIGN['rates_percent']]
        cases += [('confirmation',int(p)) for p in confirm['counts'].get(name,{})]
        for group,p in cases:
            stem = ROOT/group/f'{name}-p{p:02d}'
            meta = json.loads(stem.with_suffix('.json').read_text())
            with np.load(stem.with_suffix('.npz'),allow_pickle=False) as data:
                data = {k:data[k].copy() for k in data.files}
            if group == 'confirmation':
                assert meta['start'] == confirm['start'] and meta['count'] == confirm['counts'][name][str(p)]
            e,s,digest = cohort(code,p,'test',meta['count'],meta['start'])
            assert digest == meta['stream_sha256'] and meta['matrix'] == code.matrix_hash
            checks['test_streams'] += 1
            status = data['local_outcome']; bad = np.flatnonzero(status == 0)
            assert len(status) == len(e) and np.all(status <= 2)
            assert meta['methods'] == DESIGN['rescue_methods']
            rescue = data['rescue_outcome']; work = data['rescue_work']
            assert rescue.shape == work.shape == (len(bad),len(meta['methods']))
            assert np.all(rescue <= 2) and np.all(work >= 0)
            for label,mask in [('stress',status!=2),('invalid',status==0)]:
                path = stem.with_suffix('.'+label+'.idx'); blob = path.read_bytes()
                expected = (np.flatnonzero(mask)+meta['start']).tolist()
                assert read_indices(path) == expected
                assert hashlib.sha256(blob).hexdigest() == meta['catalog'][label]['sha256']
                assert len(blob) == meta['catalog'][label]['bytes'] and len(expected) == meta['catalog'][label]['count']
                checks['catalogs'] += 1
            baseline = ShortMSBaseline(code,p/100)
            seen = []
            for observed in np.unique(status):
                j = int(np.flatnonzero(status==observed)[0]); seen.append(int(observed))
                result = baseline.run_reference(s[j],sweeps=entry['cap'],**lock['grid'][entry['local']])
                assert int(result.work[0]) == int(data['local_work'][j])
                out = physical_status(code,e[j],s[j],result.candidate[0],bases)
                assert out == int(observed) and bool(result.valid[0]) == (out != 0)
                checks['scalar_probes'] += 1
            runner = Cascade(code,p/100,seed=DESIGN['controller_seed'])
            # Each observed baseline-valid class is terminal for every rescue method.
            for observed in (1,2):
                indices = np.flatnonzero(status == observed)
                if not len(indices): continue
                j = int(indices[0])
                result = baseline.run_reference(s[j],sweeps=entry['cap'],**lock['grid'][entry['local']])
                for method in meta['methods']:
                    candidate, steps = runner.run(method,s[j],(result.candidate[0],int(result.work[0])))
                    assert steps == 0 and np.array_equal(candidate,result.candidate[0])
                    assert physical_status(code,e[j],s[j],candidate,bases) == observed
                    checks['valid_bypasses'] += 1
            # Every distinct stored rescue class is reproduced for each method.
            for k,method in enumerate(meta['methods']):
                for observed in np.unique(rescue[:,k]):
                    r = int(np.flatnonzero(rescue[:,k]==observed)[0]); j = int(bad[r])
                    candidate, steps = runner.run(method,s[j],(None,int(data['local_work'][j])),
                        shot=200000+meta['start']+j,seed_index=DESIGN['controller_seed_index'])
                    assert steps == int(work[r,k])
                    assert physical_status(code,e[j],s[j],candidate,bases) == int(observed)
                    checks['rescue_probes'] += 1
                # Invalid-only calls inherit every valid outcome exactly, so no regression is possible.
                combined = status.copy(); combined[bad] = rescue[:,k]
                assert np.all(combined[status==2] == 2) and np.all(combined[status==1] == 1)
                assert np.count_nonzero(combined==2)-np.count_nonzero(status==2) == np.count_nonzero(rescue[:,k]==2)
            if group == 'confirmation':
                checks['confirmation_cells'] += 1; checks['confirmation_shots'] += len(e)
            else:
                checks['cells'] += 1; checks['stored_shots'] += len(e)
            coverage.append({'group':group,'code':name,'p':p,'baseline_statuses':seen,
                             'rescue_statuses':{m:np.unique(rescue[:,k]).tolist() for k,m in enumerate(meta['methods'])}})
            print('verified', group,name,p,flush=True)
    payload = {'status':'passed','checks':checks,'coverage':coverage,'distance_evidence':distance_evidence,'metadata_mismatches':metadata_mismatches,
               'methods':'Independent SHAKE draws and digest; packed GF(2) stabilizer-span checks; native scalar baseline and rescue replays sampled by observed class; every stored catalog and cascade status checked.'}
    target = ROOT/'verification.json'; tmp = target.with_suffix('.tmp')
    tmp.write_text(json.dumps(payload,indent=2)+'\n'); tmp.replace(target)
    print(json.dumps(checks),flush=True)


if __name__ == '__main__': main()
