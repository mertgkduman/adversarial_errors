import csv
import json

import numpy as np

from adversarial_errors.experiments import ExperimentConfig, replay_manifest, run_experiment


def test_experiment_writes_complete_replayable_artifacts(tmp_path) -> None:
    config = ExperimentConfig(code="surface", distance=3, iterations=4, window=3, seed=7)
    artifacts = run_experiment(config, tmp_path / "original")
    assert artifacts.manifest_path.exists()
    assert artifacts.trace_path.exists()
    assert artifacts.summary_path.exists()
    assert all(path.exists() for path in artifacts.figure_paths)
    manifest = json.loads(artifacts.manifest_path.read_text())
    assert manifest["pair"]["equal_posterior"]
    assert all(manifest["pair"]["proof"].values())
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
