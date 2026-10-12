"""Binary affine-splitter ensembles for marginal diagnostics.

The construction mirrors the affine-decoder idea in one CSS sector: append
linear functionals that split a stabilizer coset, run BP on each augmented
matrix, and combine the resulting bit probabilities.  The extra syndrome
bits are conditioned on a supplied reference error, so this module is an
oracle diagnostic rather than a deployable decoder.
"""

from __future__ import annotations

from dataclasses import dataclass
from itertools import combinations

import numpy as np
from numpy.typing import NDArray

from .algebra import binary_matrix, binary_syndrome, gf2_rank, stable_array_hash
from .bp import BinaryBPConfig, BinaryBPResult, run_binary_bp


def _frozen(array: object, dtype: object | None = None) -> np.ndarray:
    result = np.asarray(array, dtype=dtype).copy()
    result.setflags(write=False)
    return result


@dataclass(frozen=True)
class AffineCheckMember:
    member_index: int
    splitter_rows: NDArray[np.uint8]
    augmented_checks: NDArray[np.uint8]
    matrix_hash: str


@dataclass(frozen=True)
class AffineBinaryEnsembleResult:
    members: tuple[AffineCheckMember, ...]
    member_results: tuple[BinaryBPResult, ...]
    member_virtual_syndromes: tuple[NDArray[np.uint8], ...]
    marginal_probability_trace: NDArray[np.float64]
    posterior_llr_trace: NDArray[np.float64]
    hard_decision_trace: NDArray[np.uint8]
    syndrome_trace: NDArray[np.uint8]
    first_syndrome_match: int | None
    syndrome_match: bool
    config_hash: str

    @property
    def final_hard_decision(self) -> NDArray[np.uint8]:
        return self.hard_decision_trace[-1]


def build_affine_check_members(
    check_matrix: object,
    stabilizer: object,
    *,
    ensemble_size: int = 2,
    rows_per_member: int = 1,
    seed: int = 0,
) -> tuple[AffineCheckMember, ...]:
    """Build deterministic, distinct weight-one affine splitter batches.

    Every appended row raises the matrix rank and has odd overlap with the
    selected stabilizer, so its virtual syndrome separates the two members of
    the target half-stabilizer pair.  Batches are proposed in a seeded order
    and retained canonically, following the deterministic proposal/validation
    boundary used by ``affine_decoder``.
    """

    checks = binary_matrix(check_matrix)
    selected = binary_matrix(stabilizer, ndim=1)
    if selected.shape != (checks.shape[1],):
        raise ValueError("stabilizer width must match the check matrix")
    if ensemble_size < 1 or rows_per_member < 1:
        raise ValueError("ensemble_size and rows_per_member must be positive")
    if np.any(binary_syndrome(checks, selected)):
        raise ValueError("selected stabilizer must lie in the check nullspace")
    support = np.flatnonzero(selected)
    if support.size < rows_per_member:
        raise ValueError("stabilizer support is too small for the requested affine rows")

    rng = np.random.Generator(np.random.PCG64DXSM(seed))
    proposed = [int(index) for index in rng.permutation(support)]
    base_rank = gf2_rank(checks)
    accepted: list[AffineCheckMember] = []
    seen: set[tuple[int, ...]] = set()
    for proposal in combinations(proposed, rows_per_member):
        canonical = tuple(sorted(proposal))
        if canonical in seen:
            continue
        seen.add(canonical)
        splitters = np.zeros((rows_per_member, checks.shape[1]), dtype=np.uint8)
        splitters[np.arange(rows_per_member), list(canonical)] = 1
        augmented = np.vstack([checks, splitters]).astype(np.uint8, copy=False)
        if gf2_rank(augmented) != base_rank + rows_per_member:
            continue
        member_index = len(accepted)
        matrix_hash = stable_array_hash(
            augmented,
            labels=("affine-binary-check-v1", str(member_index), str(seed)),
        )
        accepted.append(
            AffineCheckMember(
                member_index=member_index,
                splitter_rows=_frozen(splitters, np.uint8),
                augmented_checks=_frozen(augmented, np.uint8),
                matrix_hash=matrix_hash,
            )
        )
        if len(accepted) == ensemble_size:
            return tuple(accepted)
    raise ValueError("could not construct the requested number of distinct affine matrices")


def average_binary_marginals(
    posterior_llr_traces: object,
) -> tuple[NDArray[np.float64], NDArray[np.float64]]:
    """Average P(bit=1) across members and return probability and LLR traces."""

    traces = np.asarray(posterior_llr_traces, dtype=np.float64)
    if traces.ndim != 3 or traces.shape[0] < 1 or not np.all(np.isfinite(traces)):
        raise ValueError("posterior_llr_traces must be a finite member×iteration×bit array")
    probabilities = np.exp(-np.logaddexp(0.0, traces))
    average = probabilities.mean(axis=0)
    epsilon = np.finfo(np.float64).eps
    bounded = np.clip(average, epsilon, 1.0 - epsilon)
    llr = np.log1p(-bounded) - np.log(bounded)
    return _frozen(average), _frozen(llr)


def run_affine_binary_ensemble(
    check_matrix: object,
    syndrome: object,
    reference_error: object,
    stabilizer: object,
    *,
    error_rate: float = 0.05,
    config: BinaryBPConfig | None = None,
    ensemble_size: int = 2,
    rows_per_member: int = 1,
    seed: int = 0,
) -> AffineBinaryEnsembleResult:
    """Run BP on affine-augmented matrices and average bit marginals."""

    checks = binary_matrix(check_matrix)
    target = binary_matrix(syndrome, ndim=1)
    error = binary_matrix(reference_error, ndim=1)
    if target.shape != (checks.shape[0],) or error.shape != (checks.shape[1],):
        raise ValueError("syndrome or reference error does not match the check matrix")
    if not np.array_equal(binary_syndrome(checks, error), target):
        raise ValueError("reference error does not produce the supplied syndrome")
    resolved = config or BinaryBPConfig()
    if resolved.trace_mode != "full":
        raise ValueError("affine marginal ensembles require full traces")
    members = build_affine_check_members(
        checks,
        stabilizer,
        ensemble_size=ensemble_size,
        rows_per_member=rows_per_member,
        seed=seed,
    )
    member_results: list[BinaryBPResult] = []
    virtual_syndromes: list[NDArray[np.uint8]] = []
    member_traces: list[NDArray[np.float64]] = []
    for member in members:
        virtual = binary_syndrome(member.splitter_rows, error)
        extended_target = np.concatenate([target, virtual])
        result = run_binary_bp(
            member.augmented_checks,
            extended_target,
            error_rate=error_rate,
            config=resolved,
        )
        assert result.trace is not None
        member_results.append(result)
        virtual_syndromes.append(_frozen(virtual, np.uint8))
        member_traces.append(result.trace)

    probability_trace, llr_trace = average_binary_marginals(np.stack(member_traces))
    hard_trace = (probability_trace > 0.5).astype(np.uint8)
    syndrome_trace = np.stack([binary_syndrome(checks, hard) for hard in hard_trace])
    matches = np.all(syndrome_trace == target[None, :], axis=1)
    matched = np.flatnonzero(matches)
    config_hash = stable_array_hash(
        checks,
        target,
        error,
        *(member.splitter_rows for member in members),
        labels=(
            "affine-binary-ensemble-v1",
            str(ensemble_size),
            str(rows_per_member),
            str(seed),
            "probability-average",
        ),
    )
    return AffineBinaryEnsembleResult(
        members=members,
        member_results=tuple(member_results),
        member_virtual_syndromes=tuple(virtual_syndromes),
        marginal_probability_trace=probability_trace,
        posterior_llr_trace=llr_trace,
        hard_decision_trace=_frozen(hard_trace, np.uint8),
        syndrome_trace=_frozen(syndrome_trace, np.uint8),
        first_syndrome_match=None if matched.size == 0 else int(matched[0]) + 1,
        syndrome_match=bool(matches[-1]),
        config_hash=config_hash,
    )

