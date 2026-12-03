"""Generate, screen and replay perfect-syndrome depolarizing-channel draws."""
import argparse
import gzip
import hashlib
import json
from itertools import chain
from pathlib import Path
import struct
from time import perf_counter
import numpy as np
from adversarial_errors.models import CSSCode


def syndromes(code, errors):
    """Return X-check then Z-check syndrome blocks for native Pauli words."""
    return np.concatenate(((errors >> 1) @ code.hx.T, (errors & 1) @ code.hz.T), axis=1) & 1


def logical_labels(code, paulis):
    """Return logical commutation labels for native Pauli words."""
    return np.concatenate(((paulis >> 1) @ code.logical_x.T, (paulis & 1) @ code.logical_z.T), axis=1) & 1

OUT = Path(__file__).resolve().parents[1] / 'results/depol-stress'
CONFIG = json.loads((OUT / 'config.json').read_text())


def get_code(name):
    if Path(name).suffix == '.npz':
        with np.load(name, allow_pickle=False) as data:
            return CSSCode('external-css', data['hx'], data['hz'])
    if name == 'bell3':
        h = np.repeat(np.eye(3, dtype=np.uint8), 2, axis=1)
        return CSSCode('bell3', h, h)
    from phase_natural import code_named
    return code_named(name)


class Draw:
    """Versioned SHAKE256 counter addressing; rejection gives uniform bounded integers."""
    def __init__(self, code, percent, stream, index):
        if index < 0 or stream not in CONFIG['streams'] or not 1 <= percent < 75:
            raise ValueError('invalid draw address')
        address = [CONFIG['format'], CONFIG['seed'], code.matrix_hash, percent, stream, index]
        self.prefix = json.dumps(address, separators=(',', ':')).encode('ascii')
        self.block = 0
        self.words = iter(())

    def integer(self, high):
        if not 0 < high <= 65536:
            raise ValueError('requested integer exceeds generator word size')
        limit = 65536 - 65536 % high
        while True:
            value = next(self.words, None)
            if value is None:
                data = hashlib.shake_256(self.prefix + struct.pack('<I', self.block)).digest(512)
                self.block += 1
                self.words = iter(struct.unpack('<256H', data))
                continue
            if value < limit:
                return value % high


def draw(code, percent, stream, index):
    rng = Draw(code, percent, stream, index)
    if stream != 'plant':
        # 300 equally likely bins; each nonidentity Pauli has percent bins.
        values = np.fromiter((rng.integer(300) for _ in range(code.n)), int, count=code.n)
        return np.where(values < 3*percent, 1 + values//percent, 0).astype(np.uint8)
    generators = [(symbol, np.flatnonzero(row)) for symbol, row in
                  chain(((1, row) for row in code.hx), ((2, row) for row in code.hz))
                  if int(row.sum()) > 0 and int(row.sum()) % 2 == 0]
    symbol, sites = generators[rng.integer(len(generators))]
    sites = sites.copy()
    for i in range(len(sites)//2):
        j = i + rng.integer(len(sites)-i)
        sites[i], sites[j] = sites[j], sites[i]
    e = np.zeros(code.n, dtype=np.uint8)
    e[sites[:len(sites)//2]] = symbol
    return e


def syndrome_bytes(s):
    return np.packbits(s, bitorder='little').tobytes()


def error_bytes(e):
    return syndrome_bytes(np.column_stack((e & 1, e >> 1)).ravel())


def digest_s(s):
    return hashlib.blake2s(syndrome_bytes(s), digest_size=12).hexdigest()


def stream_hash(h, i, e, s):
    h.update(struct.pack('<I', i) + error_bytes(e) + syndrome_bytes(s))


def shot_key(stream, index):
    return CONFIG['streams'].index(stream)*100000 + index


def classify(code, e, s, result):
    candidate, work = result
    if candidate is None:
        return [0, int(work)]
    candidate = np.asarray(candidate)
    if candidate.shape != e.shape or not np.all((candidate>=0)&(candidate<4)):
        raise ValueError('invalid Pauli representation')
    if not np.array_equal(syndromes(code, candidate[None, :])[0], s):
        raise ValueError('decoder returned a word outside the original syndrome')
    wrong = np.any(logical_labels(code, (candidate ^ e)[None, :]))
    return [1 if wrong else 2, int(work)]


def encode_indices(indices):
    """Unsigned LEB128 gaps relative to previous index (initially -1)."""
    output = bytearray()
    previous = -1
    for index in indices:
        delta = index - previous
        if delta <= 0:
            raise ValueError('indices must increase')
        while delta >= 128:
            output.append((delta & 127) | 128)
            delta >>= 7
        output.append(delta)
        previous = index
    return bytes(output)


def decode_indices(data):
    last, value, shift = -1, 0, 0
    for byte in data:
        value |= (byte & 127) << shift
        if byte & 128:
            shift += 7
        else:
            if value == 0:
                raise ValueError('zero index gap')
            last += value
            yield last
            value, shift = 0, 0
    if shift:
        raise ValueError('incomplete index')


def paths(name, percent, stream):
    basename = f'{name}-p{percent:02d}-{stream}'
    return [OUT / sub / (basename + ext) for sub, ext in
            [('rows', '.jsonl.gz'), ('catalog', '.idx'), ('metadata', '.json')]]


def run_cell(name, percent, stream):
    from depol_stress_bp import Baselines
    from depol_stress_rescue import Rescuers
    code = get_code(name)
    count = CONFIG[stream + '_draws']
    rows_path, index_path, meta_path = paths(name, percent, stream)
    for path in [rows_path, index_path, meta_path]:
        path.parent.mkdir(parents=True, exist_ok=True)
    base = Baselines(code, percent/100, CONFIG['sweeps'])
    advanced = None if stream == 'train' else Rescuers(code, percent/100)
    hits, cache = [], {}
    digest = hashlib.sha256()
    start = perf_counter()
    temp = rows_path.with_suffix('.tmp')
    with gzip.open(temp, 'wt') as f:
        for i in range(count):
            e = draw(code, percent, stream, i)
            s = syndromes(code, e[None, :])[0]
            stream_hash(digest, i, e, s)
            key = syndrome_bytes(s)
            if key not in cache:
                cache[key] = base.run(s)
            tested = {k: classify(code, e, s, v) for k, v in cache[key].items()}
            hard = all(v[0] == 0 for v in tested.values())
            if hard:
                hits.append(i)
            row = {'i': i, 'sid': digest_s(s), 'hard': hard, 'bp': tested}
            if advanced is not None:
                results = advanced.run(s, shot_key(stream, i))
                row['rescue'] = {k: [classify(code, e, s, v) for v in trials]
                                 for k, trials in results.items()}
            f.write(json.dumps(row, separators=(',', ':'), allow_nan=False)+'\n')
    blob = encode_indices(hits)
    assert list(decode_indices(blob)) == hits
    temp.replace(rows_path)
    index_path.write_bytes(blob)
    metadata = dict(format=CONFIG['format'], name=name, n=code.n, k=code.k, matrix=code.matrix_hash,
                    p_percent=percent, seed=CONFIG['seed'], stream=stream, draws=count,
                    accepted=len(hits), unique_syndromes=len(cache), hash_draw_stream=digest.hexdigest(),
                    hash_catalog=hashlib.sha256(blob).hexdigest(), seconds=perf_counter()-start,
                    symmetric_settings=base.names)
    if advanced is not None:
        metadata['unavailable'] = getattr(advanced, 'unavailable', {})
    meta_path.write_text(json.dumps(metadata, indent=2)+'\n')
    print(name, percent, stream, count, len(hits), round(metadata['seconds'], 2), flush=True)


def describe(code, percent, stream, index):
    e = draw(code, percent, stream, index)
    s = syndromes(code, e[None, :])[0]
    return dict(matrix=code.matrix_hash, p_percent=percent, stream=stream, i=index,
                error=''.join('IXZY'[v] for v in e), syndrome=''.join(map(str,s)), sid=digest_s(s))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='action', required=True)
    for name in ['run', 'replay', 'sample', 'list', 'screen']:
        p = sub.add_parser(name)
        archive = name in ('run','list')
        p.add_argument('code', choices=CONFIG['codes'] if archive else None,
                       help='built-in code name, or hx/hz NPZ for screen, sample and replay')
        p.add_argument('percent', type=int, choices=CONFIG['rates_percent'] if archive else None)
        if name not in ('sample','screen'):
            p.add_argument('stream', choices=CONFIG['streams'] if name in ('replay','list') else ['pilot','train','test','plant'])
        if name == 'screen':
            p.add_argument('syndrome', help='full 0/1 word in Hx then Hz check order')
            p.add_argument('--certify', action='store_true', help='also test the exact equivariant-readout obstruction')
        if name == 'replay':
            p.add_argument('index', type=int)
            p.add_argument('--verify-hard', action='store_true')
        if name == 'sample':
            p.add_argument('--start', type=int, default=0)
            p.add_argument('--max-draws', type=int, required=True)
            p.add_argument('--count', type=int, required=True)
            p.add_argument('--require-certificate', action='store_true',
                           help='require both exact symmetry obstructions as well as finite failure')
    args = parser.parse_args()
    if not 1 <= args.percent < 75:
        parser.error('total depolarizing percent must be an integer between 1 and 74')
    if args.action == 'run':
        run_cell(args.code, args.percent, args.stream)
        return
    code = get_code(args.code)
    if args.action == 'list':
        if args.stream == 'fresh':
            stem = OUT / 'expanded' / f'{args.code}-p{args.percent:02d}'
            path, metadata = stem.with_suffix('.idx'), stem.with_suffix('.json')
        else:
            _, path, metadata = paths(args.code, args.percent, args.stream)
        if not metadata.is_file():
            parser.error('no archived catalog for this code, rate and stream')
        meta = json.loads(metadata.read_text()); data = path.read_bytes()
        expected = meta.get('hash_catalog', meta.get('sha256_catalog'))
        if meta['matrix']!=code.matrix_hash or hashlib.sha256(data).hexdigest()!=expected:
            raise ValueError('catalog or code identity mismatch')
        print(json.dumps(list(decode_indices(data))))
        return
    if args.action == 'replay' and not args.verify_hard:
        print(json.dumps(describe(code,args.percent,args.stream,args.index)))
        return
    from depol_stress_bp import Baselines
    base = Baselines(code,args.percent/100,CONFIG['sweeps'])
    if args.action == 'screen':
        from adversarial_errors.algebra import gf2_rank
        word = args.syndrome
        if set(word)-{'0','1'} or len(word)!=len(code.hx)+len(code.hz):
            parser.error('expected one binary outcome per original check')
        s=np.fromiter((int(bit) for bit in word),np.uint8)
        for h,side in ((code.hx,s[:len(code.hx)]),(code.hz,s[len(code.hx):])):
            if gf2_rank(np.column_stack((h,side)))!=gf2_rank(h):
                parser.error('syndrome is unreachable with perfect measurements')
        passed=[name for name,(candidate,_) in base.run(s).items() if candidate is not None]
        result=dict(sid=digest_s(s),matrix=code.matrix_hash,hard=not passed,
                    valid_settings=passed,portfolio_size=len(base.names))
        if args.certify:
            from depol_stress_symmetry import certify, verify_certificate
            proof=certify(code,s)
            verify_certificate(code,s,proof)
            result['certificate']=proof
        print(json.dumps(result))
        return
    if args.action == 'replay':
        rec = describe(code,args.percent,args.stream,args.index)
        s = np.array(list(rec['syndrome']),dtype=np.uint8)
        rec['failed_settings']=[k for k,(word,_) in base.run(s).items() if word is None]
        rec['hard']=len(rec['failed_settings'])==len(base.names)
        print(json.dumps(rec))
        return
    if args.max_draws < 1 or args.count < 1 or args.start < 0:
        parser.error('sample requires positive budgets and a nonnegative start')
    from depol_stress_mine import screen
    if args.require_certificate:
        from depol_stress_symmetry import CSSSymmetry
        graph=CSSSymmetry(code)
    accepted = 0
    end = args.start + args.max_draws
    for start in range(args.start, end, 128):
        ids = range(start, min(start+128, end))
        errors = np.stack([draw(code,args.percent,'fresh',j) for j in ids])
        observations=syndromes(code,errors)
        for i,hard,s in zip(ids,screen(base,observations),observations,strict=True):
            if hard and (not args.require_certificate or graph.certify(s)['portfolio_obstructed']):
                print(json.dumps(describe(code,args.percent,'fresh',i)))
                accepted += 1
                if accepted == args.count:
                    break
        if accepted == args.count:
            break
    print(json.dumps(dict(accepted=accepted,attempts=i-args.start+1,next_start=i+1,
                          status='filled' if accepted==args.count else 'draw_limit')))


if __name__ == '__main__':
    main()
