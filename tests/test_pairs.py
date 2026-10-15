import math

import numpy as np
import pytest

from adversarial_errors.algebra import binary_syndrome, in_row_space, pauli_syndrome
from adversarial_errors.codes import standard_suite
from adversarial_errors.pairs import make_adversarial_pair


@pytest.mark.parametrize("sector", ["x", "z"])
def test_adversarial_pair_proofs_across_suite(sector: str) -> None:
    for code in standard_suite():
        error_rate = 0.07
        tolerance = 1e-10
        pair = make_adversarial_pair(
            code,
            sector=sector,
            error_rate=error_rate,
            tolerance=tolerance,
        )
        checks = code.hx if sector == "x" else code.hz
        opposing_checks = code.hz if sector == "x" else code.hx
        binary_first, binary_complement = pair.binary_errors()
        expected_proof = {
            "same_syndrome": bool(
                np.array_equal(
                    binary_syndrome(opposing_checks, binary_first),
                    binary_syndrome(opposing_checks, binary_complement),
                )
            ),
            "pauli_syndrome_agrees": bool(
                np.array_equal(
                    pauli_syndrome(code.pauli_checks, pair.first),
                    pauli_syndrome(code.pauli_checks, pair.complement),
                )
            ),
            "difference_is_stabilizer": bool(
                np.array_equal(pair.first ^ pair.complement, pair.stabilizer)
            ),
            "stabilizer_in_declared_row_space": in_row_space(
                (pair.stabilizer != 0).astype(np.uint8),
                checks,
            ),
            "equal_weight": int(np.count_nonzero(pair.first))
            == int(np.count_nonzero(pair.complement)),
            "disjoint_halves": not bool(
                set(pair.first_support).intersection(pair.complement_support)
            ),
            "support_partition": set(pair.first_support).union(pair.complement_support)
            == set(np.flatnonzero(pair.stabilizer)),
        }
        assert dict(pair.proof) == expected_proof
        assert all(expected_proof.values())
        assert pair.first_weight == int(np.count_nonzero(pair.first))
        assert pair.complement_weight == int(np.count_nonzero(pair.complement))
        assert pair.channel_model == "binary_symmetric"
        assert pair.error_rate == error_rate
        assert pair.pair_tolerance == tolerance
        expected_ratio = (pair.first_weight - pair.complement_weight) * math.log(
            error_rate / (1.0 - error_rate)
        )
        assert pair.prior_log_ratio == expected_ratio
        assert pair.equal_posterior is (
            abs(pair.prior_log_ratio) <= pair.pair_tolerance
        )


def test_adversarial_pair_proof_is_read_only() -> None:
    pair = make_adversarial_pair(standard_suite()[0])

    with pytest.raises(TypeError):
        pair.proof["same_syndrome"] = False


def test_pair_hash_remains_structural_when_provenance_changes() -> None:
    code = standard_suite()[0]
    baseline = make_adversarial_pair(code, error_rate=0.05, tolerance=1e-12)
    changed_provenance = make_adversarial_pair(
        code,
        error_rate=0.2,
        tolerance=1e-6,
    )

    assert changed_provenance.pair_hash == baseline.pair_hash


@pytest.mark.parametrize("tolerance", [-1.0, float("nan"), float("inf")])
def test_adversarial_pair_rejects_invalid_tolerance(tolerance: float) -> None:
    with pytest.raises(ValueError, match="tolerance"):
        make_adversarial_pair(standard_suite()[0], tolerance=tolerance)


def test_random_pair_selection_is_reproducible() -> None:
    code = standard_suite()[2]
    first = make_adversarial_pair(code, selection="random", seed=41)
    second = make_adversarial_pair(code, selection="random", seed=41)
    assert first.pair_hash == second.pair_hash
    assert first.first_support == second.first_support


def test_exhaustive_pair_does_not_double_count_complements() -> None:
    code = standard_suite()[0]
    pairs = [make_adversarial_pair(code, selection="exhaustive", selection_index=index) for index in range(3)]
    supports = {pair.first_support for pair in pairs}
    assert len(supports) == 3
    assert all(pair.first_support <= pair.complement_support for pair in pairs)
