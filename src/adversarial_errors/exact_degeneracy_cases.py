"""Generate globally certified tied representatives for binary CSS noise."""

from __future__ import annotations

from itertools import combinations
import numpy as np

from .models import CSSCode


class BinaryLowWeightIndex:
    """Exact syndrome and logical signature lookup through weight three.

    Integers contain the entire GF(2) signature, so the lookup has no hash
    collisions at the mathematical level. A pair list retains all colliding
    signatures to preserve the distinct-position test for weight three.
    """

    def __init__(self, code: CSSCode):
        self.code = code
        matrix = np.vstack((code.hz, code.logical_z))
        self.columns = tuple(int.from_bytes(np.packbits(matrix[:, i], bitorder="little").tobytes(), "little")
                             for i in range(code.n))
        self.singles = set(self.columns)
        self.pairs: dict[int, list[tuple[int, int]]] = {}
        for i, j in combinations(range(code.n), 2):
            self.pairs.setdefault(self.columns[i] ^ self.columns[j], []).append((i, j))

    def signature(self, error: np.ndarray) -> int:
        value = 0
        for index in np.flatnonzero(error):
            value ^= self.columns[int(index)]
        return value

    def has_weight_below(self, signature: int, weight: int) -> bool:
        if weight < 1 or weight > 4:
            raise ValueError("supported target weights are one through four")
        if signature == 0:
            return True
        if weight > 1 and signature in self.singles:
            return True
        if weight > 2 and signature in self.pairs:
            return True
        if weight > 3:
            for i, col in enumerate(self.columns):
                for j, k in self.pairs.get(signature ^ col, ()):
                    if i != j and i != k:
                        return True
        return False


class PauliLowWeightIndex:
    """Complete same-class lookup for nonidentity Pauli weight below four."""

    def __init__(self, code: CSSCode):
        x_checks = np.vstack((code.hz,code.logical_z))
        z_checks = np.vstack((code.hx,code.logical_x))
        x_count = len(x_checks)
        self.units = []
        self.columns = []
        for q in range(code.n):
            x = int.from_bytes(np.packbits(x_checks[:,q],bitorder="little").tobytes(),"little")
            z = int.from_bytes(np.packbits(z_checks[:,q],bitorder="little").tobytes(),"little") << x_count
            self.columns.append((0,x,z,x^z))
            self.units.extend((q,value) for value in (x,z,x^z))
        self.singles = {value for _,value in self.units}
        self.pairs = {}
        for (i,x),(j,y) in combinations(self.units,2):
            if i != j:
                self.pairs.setdefault(x^y,[]).append((i,j))

    def signature(self, error):
        value = 0
        for i in np.flatnonzero(error):
            value ^= self.columns[i][error[i]]
        return value

    def has_weight_below(self, signature, weight):
        if not 1 <= weight <= 4:
            raise ValueError("supported target weights are one through four")
        if signature == 0 or (weight > 1 and signature in self.singles) or (weight > 2 and signature in self.pairs):
            return True
        return weight > 3 and any(i != j and i != k for i,value in self.units
                                  for j,k in self.pairs.get(signature^value, ()))


def collect_odd_stabilizer_pauli_ties(code, *, count, seed, splitters):
    """Use a shared non-X site's Pauli weight to bisect an odd X stabilizer."""
    index = PauliLowWeightIndex(code)
    rng = np.random.default_rng(seed)
    rows = [row for row in code.hx if int(row.sum()) in (3,5,7)
            and any(int(row[list(splitter)].sum()) % 2 for splitter in splitters)]
    candidates, seen = [], set()
    for row_idx in rng.permutation(len(rows)):
        stabilizer = rows[row_idx]
        support = np.flatnonzero(stabilizer)
        half = (len(support)-1)//2
        proposals = [(center, others) for center in support
                     for others in combinations([q for q in support if q != center], half)]
        for proposal in rng.permutation(len(proposals)):
            center, others = proposals[proposal]
            first = np.zeros(code.n,dtype=np.uint8)
            first[list(others)] = 1
            first[center] = 2
            second = first ^ stabilizer
            signature = index.signature(first)
            x = first & 1
            z = first >> 1
            syndrome = (bytes((code.hz @ x) & 1), bytes((code.hx @ z) & 1))
            if syndrome in seen or index.has_weight_below(signature,half+1):
                continue
            seen.add(syndrome)
            candidates.append(dict(first=first,second=second,stabilizer=stabilizer,weight=half+1,gap=0.,
                                   gap_exact=True,channel="depolarizing",
                                   proof={"exhausted_pauli_weights":list(range(half+1)),
                                          "stabilizer_construction":"one odd X generator with a shared active Pauli site",
                                          "signature":hex(signature)}))
            if len(candidates) == count:
                return candidates
    return candidates


def collect_exact_pairs(code: CSSCode, channel: str = "x_bsc", *, count: int = 24,
                        seed: int = 0, attempts_per_stabilizer: int = 32,
                        required_odd_overlap: tuple[tuple[int, ...], ...] = ()) -> list[dict]:
    """Return equal-weight stabilizer pairs certified globally minimal.

    Every pair belongs to one stabilizer coset. Exhausting signatures below
    its weight proves both representatives are global coset leaders. The
    sampled set is a structured challenge, not an IID distribution.
    """
    if channel != "x_bsc":
        raise ValueError("exact low-weight index currently supports x_bsc")
    if count < 1 or attempts_per_stabilizer < 1:
        raise ValueError("count and attempts_per_stabilizer must be positive")
    rng = np.random.default_rng(seed)
    index = BinaryLowWeightIndex(code)
    rows = np.unique(code.hx, axis=0)
    # Odd rows can combine to an even stabilizer. Restrict pair exploration to
    # sparse rows, and deduplicate the resulting stabilizer supports.
    selected = rows[np.argsort(rows.sum(axis=1), kind="stable")[:min(64, len(rows))]]
    generated = [row.copy() for row in rows]
    generated.extend(left ^ right for left, right in combinations(selected, 2))
    stabilizers = np.unique(np.asarray(generated, dtype=np.uint8), axis=0)
    weights = np.count_nonzero(stabilizers, axis=1)
    stabilizers = stabilizers[(weights >= 2) & (weights <= 8) & (weights % 2 == 0)]
    if required_odd_overlap:
        for support in required_odd_overlap:
            if not support or len(set(support)) != len(support) or any(i < 0 or i >= code.n for i in support):
                raise ValueError("splitter support must contain distinct valid qubit indices")
        keep = np.zeros(len(stabilizers), dtype=bool)
        for support in required_odd_overlap:
            keep |= (stabilizers[:, support].sum(axis=1) & 1).astype(bool)
        stabilizers = stabilizers[keep]
    if len(stabilizers):
        stabilizers = stabilizers[rng.permutation(len(stabilizers))]
    cases, seen = [], set()
    for stabilizer in stabilizers:
        support = np.flatnonzero(stabilizer)
        half = len(support) // 2
        choices = list(combinations(support.tolist(), half))
        for choice in rng.permutation(len(choices))[:attempts_per_stabilizer]:
            first = np.zeros(code.n, dtype=np.uint8)
            first[list(choices[int(choice)])] = 1
            second = first ^ stabilizer
            signature = index.signature(first)
            if signature in seen or index.has_weight_below(signature, half):
                continue
            seen.add(signature)
            cases.append({"error": first.copy(), "first": first, "second": second,
                          "stabilizer": stabilizer.copy(), "channel": channel,
                          "weight": half, "gap": 0., "gap_exact": True,
                          "method": "complete_lower_weight_signature_search",
                          "proof": {"same_syndrome_and_logical_signature": True,
                                    "exhausted_weights": list(range(half)),
                                    "stabilizer_construction": "one_or_two_x_generators",
                                    "signature": hex(signature)}})
            if len(cases) >= count:
                return cases
    return cases
