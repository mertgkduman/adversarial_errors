import csv
import json
import math

import numpy as np
import pytest
from pydantic import ValidationError

from adversarial_errors.algebra import binary_syndrome, in_row_space, pauli_syndrome
from adversarial_errors.codes import named_code
from adversarial_errors.experiments import ExperimentConfig, replay_manifest, run_experiment


def test_experiment_writes_complete_replayable_artifacts(tmp_path) -> None:
    config = ExperimentConfig(
        code="surface",
        distance=3,
        iterations=4,
        window=3,
        seed=7,
        error_rate=0.07,
        pair_tolerance=1e-10,
    )
    artifacts = run_experiment(config, tmp_path / "original")
    assert artifacts.manifest_path.exists()
    assert artifacts.trace_path.exists()
    assert artifacts.summary_path.exists()
    assert all(path.exists() for path in artifacts.figure_paths)
    manifest = json.loads(artifacts.manifest_path.read_text())
    pair = manifest["pair"]
    code = named_code(config.code, config.distance)
    local_pauli = np.uint8(1 if config.sector == "x" else 2)
    first = np.zeros(code.n, dtype=np.uint8)
    complement = np.zeros(code.n, dtype=np.uint8)
    stabilizer = np.zeros(code.n, dtype=np.uint8)
    first[pair["first_support"]] = local_pauli
    complement[pair["complement_support"]] = local_pauli
    stabilizer[pair["stabilizer_support"]] = local_pauli
    binary_first = (first != 0).astype(np.uint8)
    binary_complement = (complement != 0).astype(np.uint8)
    checks = code.hx if config.sector == "x" else code.hz
    opposing_checks = code.hz if config.sector == "x" else code.hx
    recomputed_proof = {
        "same_syndrome": bool(
            np.array_equal(
                binary_syndrome(opposing_checks, binary_first),
                binary_syndrome(opposing_checks, binary_complement),
            )
        ),
        "pauli_syndrome_agrees": bool(
            np.array_equal(
                pauli_syndrome(code.pauli_checks, first),
                pauli_syndrome(code.pauli_checks, complement),
            )
        ),
        "difference_is_stabilizer": bool(
            np.array_equal(first ^ complement, stabilizer)
        ),
        "stabilizer_in_declared_row_space": in_row_space(
            (stabilizer != 0).astype(np.uint8), checks
        ),
        "equal_weight": int(np.count_nonzero(first))
        == int(np.count_nonzero(complement)),
        "disjoint_halves": not bool(
            set(pair["first_support"]).intersection(pair["complement_support"])
        ),
        "support_partition": set(pair["first_support"]).union(
            pair["complement_support"]
        )
        == set(pair["stabilizer_support"]),
    }
    assert isinstance(pair["proof"], dict)
    assert pair["proof"] == recomputed_proof
    assert all(recomputed_proof.values())
    assert pair["first_weight"] == int(np.count_nonzero(first))
    assert pair["complement_weight"] == int(np.count_nonzero(complement))
    assert pair["channel_model"] == "binary_symmetric"
    assert pair["error_rate"] == config.error_rate
    assert pair["pair_tolerance"] == config.pair_tolerance
    expected_ratio = (pair["first_weight"] - pair["complement_weight"]) * math.log(
        config.error_rate / (1.0 - config.error_rate)
    )
    assert pair["prior_log_ratio"] == expected_ratio
    assert pair["equal_posterior"] is (
        abs(pair["prior_log_ratio"]) <= pair["pair_tolerance"]
    )
    assert set(manifest["artifacts"]) == {"traces.npz", "summary.csv", "marginal_trace.png", "temporal_mean.png"}
    with np.load(artifacts.trace_path) as traces:
        assert np.array_equal(traces["binary_first_llr"], traces["binary_complement_llr"])
        assert np.array_equal(traces["bp4_first_log_weights"], traces["bp4_complement_log_weights"])
    with artifacts.summary_path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle))
    assert all("mean_averaged_abs_llr" in row for row in rows)
    assert all(float(row["mean_averaged_abs_llr"]) >= float(row["mean_abs_averaged_llr"]) for row in rows)
    comparison = replay_manifest(artifacts.manifest_path, tmp_path / "replay")
    assert comparison == {"trace_equal": True, "discrete_equal": True, "passed": True}


@pytest.mark.parametrize(
    "pair_tolerance",
    [-1.0, float("nan"), float("inf"), float("-inf")],
)
def test_experiment_config_rejects_invalid_pair_tolerance(
    pair_tolerance: float,
) -> None:
    with pytest.raises(ValidationError):
        ExperimentConfig(code="surface", pair_tolerance=pair_tolerance)


def test_experiment_config_defaults_pair_tolerance() -> None:
    assert ExperimentConfig(code="surface").pair_tolerance == 1e-12


def test_z_sector_experiment_uses_matching_css_decoder(tmp_path) -> None:
    artifacts = run_experiment(
        ExperimentConfig(code="color", distance=3, sector="z", iterations=3, window=2),
        tmp_path,
    )
    assert artifacts.manifest["pair"]["sector"] == "z"
    assert set(artifacts.manifest["decoders"]) == {"binary", "bp4"}


def test_experiment_records_damping(tmp_path) -> None:
    artifacts = run_experiment(
        ExperimentConfig(code="color", distance=3, iterations=3, window=2, damping=0.5),
        tmp_path,
    )
    assert artifacts.manifest["resolved_config"]["damping"] == 0.5


def test_affine_experiment_records_two_matrices_and_probability_trace(tmp_path) -> None:
    artifacts = run_experiment(
        ExperimentConfig(
            code="surface",
            distance=3,
            iterations=4,
            window=2,
            seed=19,
            decoders=("affine_binary",),
        ),
        tmp_path,
    )
    record = artifacts.manifest["decoders"]["affine_binary"]
    assert record["ensemble_size"] == 2
    assert record["syndrome_conditioning"].startswith("oracle-conditioned")
    assert len({member["matrix_hash"] for member in record["members"]}) == 2
    n = artifacts.manifest["code"]["n"]
    with np.load(artifacts.trace_path) as traces:
        for representative in ("first", "complement"):
            assert traces[f"affine_binary_{representative}_probability"].shape == (4, n)
            assert traces[f"affine_binary_{representative}_llr"].shape == (4, n)
            assert traces[f"affine_binary_{representative}_member_0_llr"].shape == (4, n)
            assert traces[f"affine_binary_{representative}_member_1_llr"].shape == (4, n)
