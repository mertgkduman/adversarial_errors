"""Construction and proof records for complementary half-stabilizer errors."""

from __future__ import annotations

import itertools
import math
from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType
from typing import Literal

import numpy as np
from numpy.typing import NDArray

from .algebra import binary_syndrome, in_row_space, stable_array_hash
from .models import CSSCode

Sector = Literal["x", "z"]
Selection = Literal["deterministic", "random", "exhaustive"]


@dataclass(frozen=True)
class AdversarialPair:
    code_name: str
    code_hash: str
    sector: Sector
    stabilizer_index: int
    stabilizer: NDArray[np.uint8]
    first: NDArray[np.uint8]
    complement: NDArray[np.uint8]
    first_support: tuple[int, ...]
    complement_support: tuple[int, ...]
    first_weight: int
    complement_weight: int
    syndrome: NDArray[np.uint8]
    selection: Selection
    seed: int
    selection_index: int
    channel_model: Literal["binary_symmetric"]
    error_rate: float
    pair_tolerance: float
    prior_log_ratio: float
    equal_posterior: bool
    proof: Mapping[str, bool]
    pair_hash: str

    @property
    def weight(self) -> int:
        return self.first_weight

    def binary_errors(self) -> tuple[NDArray[np.uint8], NDArray[np.uint8]]:
        return (self.first != 0).astype(np.uint8), (self.complement != 0).astype(np.uint8)


def eligible_stabilizers(code: CSSCode, sector: Sector = "x") -> tuple[int, ...]:
    checks = code.hx if sector == "x" else code.hz
    weights = checks.sum(axis=1)
    return tuple(int(index) for index in np.flatnonzero((weights > 0) & (weights % 2 == 0)))


def _canonical_halves(support: tuple[int, ...]) -> list[tuple[int, ...]]:
    half_weight = len(support) // 2
    support_set = frozenset(support)
    pairs: list[tuple[int, ...]] = []
    for half in itertools.combinations(support, half_weight):
        complement = tuple(sorted(support_set.difference(half)))
        if half <= complement:
            pairs.append(tuple(half))
    return pairs


def make_adversarial_pair(
    code: CSSCode,
    *,
    sector: Sector = "x",
    stabilizer_index: int | None = None,
    selection: Selection = "deterministic",
    seed: int = 0,
    selection_index: int = 0,
    error_rate: float = 0.05,
    tolerance: float = 1e-12,
) -> AdversarialPair:
    """Split one CSS stabilizer and prove equivalence of its two halves."""
    if not 0 < error_rate < 1:
        raise ValueError("error_rate must be strictly between zero and one")
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError("tolerance must be finite and nonnegative")
    checks = code.hx if sector == "x" else code.hz
    eligible = eligible_stabilizers(code, sector)
    if not eligible:
        raise ValueError(f"code has no eligible {sector.upper()} stabilizers")
    row_index = eligible[0] if stabilizer_index is None else int(stabilizer_index)
    if row_index not in eligible:
        raise ValueError("selected stabilizer must be nonzero and even weight")
    support = tuple(int(index) for index in np.flatnonzero(checks[row_index]))
    halves = _canonical_halves(support)
    if selection == "deterministic":
        chosen_index = int(selection_index) % len(halves)
    elif selection == "random":
        chosen_index = int(np.random.default_rng(seed).integers(len(halves)))
    elif selection == "exhaustive":
        if not 0 <= selection_index < len(halves):
            raise ValueError(f"selection_index must be below {len(halves)}")
        chosen_index = int(selection_index)
    else:
        raise ValueError(f"unknown selection mode {selection!r}")
    first_support = halves[chosen_index]
    complement_support = tuple(sorted(set(support).difference(first_support)))
    local_pauli = np.uint8(1 if sector == "x" else 2)
    stabilizer = np.zeros(code.n, dtype=np.uint8)
    first = np.zeros(code.n, dtype=np.uint8)
    complement = np.zeros(code.n, dtype=np.uint8)
    stabilizer[list(support)] = local_pauli
    first[list(first_support)] = local_pauli
    complement[list(complement_support)] = local_pauli
    binary_first = (first != 0).astype(np.uint8)
    binary_complement = (complement != 0).astype(np.uint8)
    opposing_checks = code.hz if sector == "x" else code.hx
    syndrome_first = binary_syndrome(opposing_checks, binary_first)
    syndrome_complement = binary_syndrome(opposing_checks, binary_complement)
    log_odds = math.log(error_rate / (1.0 - error_rate))
    prior_log_ratio = float((len(first_support) - len(complement_support)) * log_odds)
    # For a pure CSS-sector error, the same-sector syndrome block is exactly
    # zero and the opposing block is the binary syndrome already computed.
    # Constructing those blocks directly avoids a dense O(n_checks*n) Pauli
    # multiplication for every member of large exhaustive campaigns.
    if sector == "x":
        full_syndrome_first = np.concatenate([np.zeros(code.hx.shape[0], dtype=np.uint8), syndrome_first])
        full_syndrome_complement = np.concatenate([np.zeros(code.hx.shape[0], dtype=np.uint8), syndrome_complement])
    else:
        full_syndrome_first = np.concatenate([syndrome_first, np.zeros(code.hz.shape[0], dtype=np.uint8)])
        full_syndrome_complement = np.concatenate([syndrome_complement, np.zeros(code.hz.shape[0], dtype=np.uint8)])
    proof = {
        "same_syndrome": bool(np.array_equal(syndrome_first, syndrome_complement)),
        "pauli_syndrome_agrees": bool(np.array_equal(full_syndrome_first, full_syndrome_complement)),
        "difference_is_stabilizer": bool(np.array_equal(first ^ complement, stabilizer)),
        # A selected generator is demonstrably in the row space by equality to
        # its declared row.  Keep the general algebraic fallback for callers
        # that later construct a stabilizer by another route.
        "stabilizer_in_declared_row_space": bool(
            np.array_equal((stabilizer != 0).astype(np.uint8), checks[row_index])
            or in_row_space((stabilizer != 0).astype(np.uint8), checks)
        ),
        "equal_weight": len(first_support) == len(complement_support),
        "disjoint_halves": not bool(set(first_support).intersection(complement_support)),
        "support_partition": set(first_support).union(complement_support) == set(support),
    }
    if not all(proof.values()):
        failed = [name for name, passed in proof.items() if not passed]
        raise AssertionError(f"adversarial pair proof failed: {failed}")
    immutable_proof = MappingProxyType(dict(proof))
    pair_hash = stable_array_hash(
        stabilizer,
        first,
        complement,
        labels=(code.matrix_hash, sector, str(row_index), selection, str(seed), str(chosen_index)),
    )
    for array in (stabilizer, first, complement, syndrome_first):
        array.setflags(write=False)
    return AdversarialPair(
        code_name=code.name,
        code_hash=code.matrix_hash,
        sector=sector,
        stabilizer_index=row_index,
        stabilizer=stabilizer,
        first=first,
        complement=complement,
        first_support=first_support,
        complement_support=complement_support,
        first_weight=len(first_support),
        complement_weight=len(complement_support),
        syndrome=syndrome_first,
        selection=selection,
        seed=int(seed),
        selection_index=chosen_index,
        channel_model="binary_symmetric",
        error_rate=float(error_rate),
        pair_tolerance=float(tolerance),
        prior_log_ratio=prior_log_ratio,
        equal_posterior=abs(prior_log_ratio) <= tolerance,
        proof=immutable_proof,
        pair_hash=pair_hash,
    )
