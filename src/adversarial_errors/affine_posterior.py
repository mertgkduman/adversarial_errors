"""Exact binary affine weight enumerators and sampled posterior estimates."""
from __future__ import annotations

import ctypes as ct
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations
import math

import numpy as np

from .algebra import gf2_rref


def packed(bits):
    values = np.asarray(bits, dtype=np.uint8)
    width = max(1, (values.shape[-1]+63)//64)
    small = np.packbits(values, axis=-1, bitorder="little")
    result = np.zeros((*small.shape[:-1], 8*width), dtype=np.uint8)
    result[..., :small.shape[-1]] = small
    return result.view("<u8")


class HistogramKernel:
    def __init__(self, path, threads=1):
        self.library = ct.CDLL(str(path))
        pointer = np.ctypeslib.ndpointer(flags="C_CONTIGUOUS")
        self.library.affine_histogram.argtypes = [ct.c_int,ct.c_int,pointer,pointer,ct.c_uint64,ct.c_int,pointer]
        self.library.affine_histogram.restype = ct.c_int
        self.library.expand_affine.argtypes = [ct.c_int,ct.c_int,ct.c_int,pointer,pointer,pointer,pointer]
        self.library.expand_affine.restype = None
        self.threads = threads

    def histogram(self, basis, offset, character=0):
        n = len(offset)
        bins = np.zeros(n+1, dtype=np.int64)
        if self.library.affine_histogram(n,len(basis),packed(basis),packed(offset),character,self.threads,bins):
            raise ValueError("unsupported histogram geometry or thread count")
        return tuple(map(int,bins))

    def expand(self, base, basis, flips):
        out = np.empty((len(flips),len(base)),dtype=np.uint64)
        bits = packed(flips)
        self.library.expand_affine(len(flips),len(base),bits.shape[1],base,basis,bits,out)
        return out


@dataclass(frozen=True)
class AffineSpace:
    rows: np.ndarray
    rhs: np.ndarray
    pivots: tuple[int, ...]

    @classmethod
    def reduce(cls, check, target, order=None):
        check = np.asarray(check,dtype=np.uint8)
        target = np.asarray(target,dtype=np.uint8)
        if check.ndim != 2 or target.shape != (len(check),):
            raise ValueError("affine system shape mismatch")
        n = check.shape[1]
        perm = np.arange(n) if order is None else np.asarray(order,dtype=int)
        if perm.shape != (n,) or not np.array_equal(np.sort(perm),np.arange(n)):
            raise ValueError("affine ordering must permute all coordinates")
        reduced, leading = gf2_rref(np.column_stack((check[:,perm],target)))
        if n in leading:
            return None
        return cls(reduced[:len(leading),np.argsort(perm)],reduced[:len(leading),n],
                   tuple(int(perm[i]) for i in leading))

    def basis(self):
        n = self.rows.shape[1]
        pivots = np.asarray(self.pivots,dtype=int)
        free = np.flatnonzero(~np.isin(np.arange(n),pivots))
        offset = np.zeros(n,dtype=np.uint8)
        offset[pivots] = self.rhs
        basis = np.zeros((len(free),n),dtype=np.uint8)
        basis[np.arange(len(free)),free] = 1
        basis[:,pivots] = self.rows[:,free].T
        return free,offset,basis


@lru_cache(maxsize=8)
def krawtchouk(n):
    table = []
    for j in range(n+1):
        row = [1]
        if n:
            row.append(n-2*j)
        for w in range(1,n):
            numerator = (n-2*j)*row[w]-(n-w+1)*row[w-1]
            value, remainder = divmod(numerator,w+1)
            if remainder:
                raise ArithmeticError("nonintegral Krawtchouk coefficient")
            row.append(value)
        table.append(tuple(row))
    return tuple(table)


def transform_dual(signed_bins, rank):
    n = len(signed_bins)-1
    table = krawtchouk(n)
    counts = []
    for w in range(n+1):
        numerator = sum(value*table[j][w] for j,value in enumerate(signed_bins) if value)
        count,remainder = divmod(numerator,1 << rank)
        if remainder or count < 0:
            raise ArithmeticError("invalid affine coefficient after exact inversion")
        counts.append(count)
    return tuple(counts)


def exact_counts(kernel, check, target, *, pins=(), max_bits=32, prefer=None):
    check = np.asarray(check,dtype=np.uint8)
    target = np.asarray(target,dtype=np.uint8)
    n = check.shape[1]
    fixed = dict(pins)
    if len(fixed) != len(pins) or any(not 0 <= i < n or bit not in (0,1) for i,bit in fixed.items()):
        raise ValueError("pins must be distinct binary positions")
    keep = [i for i in range(n) if i not in fixed]
    ones = [i for i,value in fixed.items() if value]
    if ones:
        target = target ^ np.bitwise_xor.reduce(check[:,ones],axis=1)
    space = AffineSpace.reduce(check[:,keep],target)
    if space is None:
        return tuple(0 for _ in range(n+1)),{"method":"inconsistent","bits":0}
    rank = len(space.pivots)
    nullity = len(keep)-rank
    dual = rank < nullity if prefer is None else prefer == "dual"
    bits = rank if dual else nullity
    if bits > max_bits or len(keep)>256:
        raise ValueError(f"exact {('dual' if dual else 'primal')} calculation needs 2^{bits} states at length {len(keep)}")
    if dual:
        sign = int.from_bytes(np.packbits(space.rhs,bitorder="little").tobytes(),"little")
        signed = kernel.histogram(space.rows,np.zeros(len(keep),dtype=np.uint8),sign)
        if sum(signed) != (0 if sign else 1 << rank):
            raise ArithmeticError("wrong character sum")
        counts = transform_dual(signed,rank)
    else:
        _,offset,basis = space.basis()
        counts = kernel.histogram(basis,offset)
    if sum(counts) != 1 << nullity:
        raise ArithmeticError("affine solution count fails rank certificate")
    shifted = (0,)*len(ones)+counts+(0,)*(len(fixed)-len(ones))
    return shifted,{"method":"dual" if dual else "primal","bits":bits,"rank":rank,"nullity":nullity}


def iid_mass(counts,p):
    rate = Fraction(p)
    if not 0 < rate < 1:
        raise ValueError("noise rate must be strictly between zero and one")
    n = len(counts)-1
    a,b = rate.numerator,rate.denominator
    return Fraction(sum(count*a**w*(b-a)**(n-w) for w,count in enumerate(counts) if count),b**n)


def low_weight_support(check,target,cutoff):
    """Find the entire affine support through cutoff <= 7 by an ordered split."""
    if cutoff not in range(8):
        raise ValueError("implemented exhaustive weight cutoff is at most seven")
    n = check.shape[1]
    columns = [int.from_bytes(np.packbits(c,bitorder="little").tobytes(),"little") for c in check.T]
    rhs = int.from_bytes(np.packbits(target,bitorder="little").tobytes(),"little")
    tables = {0:{0:[()]}}
    if cutoff >= 2:
        for width in range(1,cutoff//2+1):
            table = {}
            for positions,signature in patterns(columns,width):
                table.setdefault(signature,[]).append(positions)
            tables[width] = table
    support = []
    for w in range(cutoff+1):
        left = w//2
        for right,signature in patterns(columns,w-left):
            for head in tables[left].get(rhs^signature,()):
                if not head or head[-1] < right[0]:
                    value = np.zeros(n,dtype=np.uint8)
                    value[list(head+right)] = 1
                    support.append(value)
    return np.asarray(support,dtype=np.uint8).reshape(-1,n)


def patterns(columns,width):
    if width == 0:
        yield (),0
    elif width == 1:
        yield from (((i,),value) for i,value in enumerate(columns))
    elif width == 2:
        for i,j in combinations(range(len(columns)),2):
            yield (i,j),columns[i]^columns[j]
    elif width == 3:
        for i,j,k in combinations(range(len(columns)),3):
            yield (i,j,k),columns[i]^columns[j]^columns[k]
    else:
        for i,j,k,l in combinations(range(len(columns)),4):
            yield (i,j,k,l),columns[i]^columns[j]^columns[k]^columns[l]
