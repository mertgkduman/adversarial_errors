import numpy as np
import pytest

from adversarial_errors.codes import standard_suite
from adversarial_errors.pairs import make_adversarial_pair


@pytest.mark.parametrize("sector", ["x", "z"])
def test_adversarial_pair_proofs_across_suite(sector: str) -> None:
    for code in standard_suite():
        pair = make_adversarial_pair(code, sector=sector, error_rate=0.07)
        assert all(pair.proof.values())
        assert pair.equal_posterior
        assert pair.prior_log_ratio == 0.0
        assert np.array_equal(pair.first ^ pair.complement, pair.stabilizer)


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
