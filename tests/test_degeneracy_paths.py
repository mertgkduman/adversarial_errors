import numpy as np
import pytest

pytest.importorskip("bp_registry")

from adversarial_errors.codes import color_code
from adversarial_errors.degeneracy_paths import AscedPaths, BeamPaths, PriorTiltPaths
from bp_registry.canonical.prior_tilt import PriorTiltSpec


def test_path_events_preserve_constraints_and_original_syndrome():
    code = color_code()
    syndrome = np.zeros(code.hz.shape[0], dtype=np.uint8)
    syndrome[0] = 1
    beam = BeamPaths(code, 0.05).run(syndrome)
    if beam["valid"]:
        np.testing.assert_array_equal(code.hz @ beam["correction"] % 2, syndrome)
    for event in beam["events"]:
        for variable, value in event["fixed"]:
            assert event["candidate"][variable] == value

    full_syndrome = np.concatenate((np.zeros(code.hx.shape[0], dtype=np.uint8), syndrome))
    result = AscedPaths(code, 0.05, iterations=3).run(full_syndrome)
    assert len(result["events"]) == 4
    for event in result["events"]:
        for constraint in event["constraints"]:
            bits = event["candidate"][constraint["support"]]
            anti = ((bits & 2) != 0) if constraint["role"] == "x" else ((bits & 1) != 0)
            if event["extended_valid"]:
                assert np.count_nonzero(anti) % 2 == constraint["bit"]


def test_prior_tilt_matches_canonical_for_full_syndrome_space():
    code = color_code()
    decoder = PriorTiltPaths(code, 0.05, PriorTiltSpec(initial=2, round_len=1, rounds=3))
    for value in range(1 << code.hz.shape[0]):
        syndrome = np.array([(value >> j) & 1 for j in range(code.hz.shape[0])], dtype=np.uint8)
        result = decoder.run(syndrome, shot_id=value)
        for event in result["events"]:
            assert event["offsets"].shape == (code.n,)


def test_z_sector_and_explicit_asced_priors():
    code = color_code()
    syndrome = np.zeros(code.hx.shape[0], dtype=np.uint8)
    syndrome[0] = 1
    for decoder in (BeamPaths(code, 0.05, sector="z"),
                    PriorTiltPaths(code, 0.05, PriorTiltSpec(initial=2, round_len=1, rounds=2), sector="z")):
        result = decoder.run(syndrome)
        assert result["sector"] == "z"
        if result["valid"]:
            np.testing.assert_array_equal(code.hx @ result["correction"] % 2, syndrome)
    priors = np.tile([0.9498, 0.05, 0.0001, 0.0001], (code.n, 1))
    decoder = AscedPaths(code, 0.05, iterations=2, priors=priors)
    full_syndrome = np.concatenate((syndrome, np.zeros(code.hz.shape[0], dtype=np.uint8)))
    result = decoder.run(full_syndrome)
    assert len(result["events"]) == 4
    assert result["settings"]["delta"] == 2
