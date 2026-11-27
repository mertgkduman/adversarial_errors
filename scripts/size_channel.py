"""Measure the distribution of the top-two physical weight gap in the drawn X class."""
import argparse
import ctypes as ct
import hashlib
import itertools
import json
import math
import os
from pathlib import Path

import numpy as np

from adversarial_errors.algebra import gf2_row_basis
from adversarial_errors.codes import bb_code, cyclic_hgp_code, surface_code
from adversarial_errors.models import CSSCode

RATES = (.005, .01, .02, .03, .04, .05, .06, .07, .08, .09, .10, .11, .12, .14)
U8 = np.ctypeslib.ndpointer(np.uint8, flags="C_CONTIGUOUS")
I32 = np.ctypeslib.ndpointer(np.int32, flags="C_CONTIGUOUS")
F64 = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")


def get_code(name):
    if name.startswith("toric"):
        return surface_code(int(name[5:]))
    if name.startswith("bb"):
        return bb_code(int(name[2:]))
    length = int(name[3:])
    if length == 15:
        return cyclic_hgp_code()
    power = {3: 2, 7: 3}[length]
    eye = np.eye(length, dtype=np.uint8)
    h = eye ^ np.roll(eye, 1, axis=1) ^ np.roll(eye, power, axis=1)
    return CSSCode(name, np.hstack([np.kron(h, eye), np.kron(eye, h.T)]),
                   np.hstack([np.kron(eye, h), np.kron(h.T, eye)]))


def check_matrix(code):
    # Low k bits are the logical label, remaining bits specify the syndrome.
    return np.vstack([code.logical_z, gf2_row_basis(code.hz)])


def spectra(code):
    checks = check_matrix(code)
    cells = np.arange(1 << len(checks))
    counts = np.zeros((len(cells), code.n + 1), dtype=np.int64)
    counts[0, 0] = 1
    for i, col in enumerate(checks.T):
        offset = int(col @ (1 << np.arange(len(col))))
        counts[:, 1:i+2] += counts[cells ^ offset, :i+1]
    assert np.all(counts.sum(axis=1) == 1 << code.rank_x)
    assert counts.sum(axis=0).tolist() == [math.comb(code.n, w) for w in range(code.n+1)]
    return counts


def leading(counts):
    weights = np.arange(counts.shape[1])
    first = (counts > 0).argmax(axis=1)
    second = np.where(counts[np.arange(len(counts)), first] >= 2, first,
                      np.min(np.where((counts > 0) & (weights > first[:, None]), weights,
                                      counts.shape[1]), axis=1))
    return first, second - first


def load_toric(library):
    fn = ct.CDLL(str(library.resolve())).toric_class
    fn.restype = None
    fn.argtypes = [ct.c_int, U8, ct.c_double, I32, F64]
    return fn


def stream(seed, name, p):
    key = hashlib.sha256(f"{seed}/{name}/{p:.8f}".encode()).digest()
    return np.random.default_rng(int.from_bytes(key[:16], "little"))


def run(args):
    out = args.output
    out.mkdir(exist_ok=True, parents=True)
    code = get_code(args.code)
    meta = dict(code=args.code, n=code.n, k=code.k, rank_x=code.rank_x,
                matrix_hash=code.matrix_hash, canonical_hash=code.canonical_hash,
                mode=args.mode, seed=None if args.mode=="exact" else args.seed,
                shots=0 if args.mode=="exact" else args.shots, rates=args.rates,
                budget=args.budget if args.mode=="bounded" else None, numpy=np.__version__)
    if args.mode == "exact":
        counts = spectra(code)
        np.savez_compressed(out/f"{args.code}-spectra.npz", counts=counts)
    else:
        if args.mode == "surface":
            fn = load_toric(args.library)
            d = int(args.code[5:])
        else:
            fn = ct.CDLL(str(args.library.resolve())).certify
            fn.restype = None
            fn.argtypes = [ct.c_int, ct.c_int, ct.c_int, ct.c_int, U8, U8, U8, ct.c_int, I32]
            checks = np.ascontiguousarray(np.vstack([code.hz, code.logical_z]))
            verify_six(code)
        for p in args.rates:
            errors = (stream(args.seed, args.code, p).random((args.shots, code.n)) < p).astype(np.uint8)
            bounds = np.empty((args.shots, 2), dtype=np.int32)
            work = np.zeros((args.shots, 2), dtype=np.int32)
            mass = np.empty((args.shots, 4)) if args.mode == "surface" else None
            for row, error in enumerate(errors):
                if mass is not None:
                    info = np.empty(2, np.int32)
                    fn(d, error, p, info, mass[row])
                    bounds[row] = info[1]
                    work[row, 0] = info[0]
                else:
                    info = np.empty(4, np.int32)
                    fn(code.n, len(code.hx), len(code.hz), code.k, code.hx, checks,
                       error, args.budget, info)
                    bounds[row], work[row] = info[:2], info[2:]
            arrays = dict(errors=np.packbits(errors, axis=1), gap_bounds=bounds, work=work)
            if mass is not None:
                assert np.all(np.isfinite(mass)) and np.all(mass > 0)
                arrays["class_given_syndrome"] = mass / mass.sum(axis=1, keepdims=True)
                zero_mass = np.empty(4)
                fn(d, np.zeros(code.n, np.uint8), p, np.empty(2,np.int32), zero_mass)
                arrays["identity_class_mass"] = (1-p)**code.n * zero_mass[0]
            np.savez_compressed(out/f"{args.code}-{p:.3f}.npz", **arrays)
    (out/f"{args.code}.json").write_text(json.dumps(meta, indent=2)+"\n")


def refine(args):
    out = args.output
    manifest = out/f"{args.code}.json"
    meta = json.loads(manifest.read_text())
    assert meta["mode"] == "bounded" and args.budget > meta["budget"]
    code = get_code(args.code)
    verify_six(code)
    assert code.canonical_hash == meta["canonical_hash"]
    checks = np.ascontiguousarray(np.vstack([code.hz, code.logical_z]))
    lib = ct.CDLL(str(args.library.resolve()))
    fn = lib.certify_packed if args.packing else lib.certify
    fn.restype = None
    fn.argtypes = [ct.c_int, ct.c_int, ct.c_int, ct.c_int, U8, U8, U8, ct.c_int, I32]
    for p in args.rates:
        path = out/f"{args.code}-{p:.3f}.npz"
        with np.load(path) as source:
            arrays = dict(source)
        bounds, work = arrays["gap_bounds"], arrays["work"]
        errors = np.unpackbits(arrays["errors"], axis=1)[:, :code.n]
        for i in np.flatnonzero(bounds[:,0] < bounds[:,1]):
            info = np.empty(4, np.int32)
            fn(code.n, len(code.hx), len(code.hz), code.k, code.hx, checks,
               np.ascontiguousarray(errors[i]), args.budget, info)
            old_lo, old_hi = bounds[i]
            bounds[i] = [max(old_lo, info[0]), min(old_hi, info[1])]
            assert bounds[i,0] <= bounds[i,1]
            work[i] = [max(work[i,0], info[2]), info[3]]
        tmp = path.with_suffix(".tmp.npz")
        np.savez_compressed(tmp, **arrays)
        os.replace(tmp, path)
        meta.setdefault("packing_budget" if args.packing else "refinement_budget", {})[str(p)] = args.budget
        manifest.write_text(json.dumps(meta, indent=2)+"\n")


def verify_six(code):
    # A dependency of <=4 columns would cause a collision among weight <=2 keys.
    assert np.all(code.hx.sum(axis=1) == 6)
    assert np.all(code.hz.sum(axis=0) <= 3)
    cols = [int.from_bytes(np.packbits(col).tobytes(), "big") for col in check_matrix(code).T]
    keys = {0, *cols, *(a ^ b for a, b in itertools.combinations(cols, 2))}
    assert len(keys) == 1 + code.n + math.comb(code.n, 2)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["exact", "surface", "bounded", "refine"])
    parser.add_argument("code")
    parser.add_argument("--output", type=Path, default=Path("results/degeneracy-size/raw"))
    parser.add_argument("--library", type=Path)
    parser.add_argument("--packing", action="store_true")
    parser.add_argument("--seed", type=int, default=26112709)
    parser.add_argument("--shots", type=int, default=1024)
    parser.add_argument("--budget", type=int, default=1500)
    parser.add_argument("--rates", type=float, nargs="+", default=RATES)
    args = parser.parse_args()
    (refine if args.mode == "refine" else run)(args)
