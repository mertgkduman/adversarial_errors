from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from types import MappingProxyType

import numpy as np
import pytest

from adversarial_errors.algebra import (
    binary_syndrome,
    css_commutes,
    gf2_rank,
    in_row_space,
    pauli_syndrome,
)
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.codes import color_code, surface_code
from adversarial_errors.diagnostics import diagnose_scalar_trace
from adversarial_errors.experiments import ExperimentConfig, run_experiment
from adversarial_errors.models import CSSCode
from adversarial_errors.pairs import eligible_stabilizers, make_adversarial_pair


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PHASE1_CONFIG = REPOSITORY_ROOT / "examples" / "phase1_binary.toml"
EVIDENCE_MATRIX = (
    REPOSITORY_ROOT
    / ".planning"
    / "phases"
    / "01-binary-adversarial-trace-mvp"
    / "01-REQUIREMENT-EVIDENCE.md"
)
PHASE1_REQUIREMENTS = {
    "CODE-01",
    "CODE-02",
    "CODE-03",
    "PAIR-01",
    "PAIR-03",
    "PAIR-04",
    "BINA-01",
    "BINA-02",
    "BINA-03",
    "DIAG-01",
    "DIAG-02",
    "EXPR-01",
}


def _run(command: list[str], *, cwd: Path, check: bool = True) -> subprocess.CompletedProcess[str]:
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    return subprocess.run(
        command,
        cwd=cwd,
        env=environment,
        check=check,
        capture_output=True,
        text=True,
        timeout=180,
    )


@pytest.fixture(scope="module")
def binary_sector_artifacts(
    tmp_path_factory: pytest.TempPathFactory,
) -> dict[str, tuple[ExperimentConfig, object]]:
    root = tmp_path_factory.mktemp("phase1-binary-sectors")
    artifacts: dict[str, tuple[ExperimentConfig, object]] = {}
    for sector in ("x", "z"):
        config = ExperimentConfig(
            code="color",
            distance=3,
            sector=sector,
            error_rate=0.07,
            pair_tolerance=1e-10,
            iterations=5,
            window=4,
            decoders=("binary",),
            seed=17,
        )
        artifacts[sector] = (config, run_experiment(config, root / sector))
    return artifacts


def test_code_01_phase_free_import_and_dual_hash_identity() -> None:
    generated = surface_code(3)
    imported = CSSCode.from_pauli_checks("imported-alias", generated.pauli_checks)

    assert np.array_equal(imported.hx, generated.hx)
    assert np.array_equal(imported.hz, generated.hz)
    assert imported.matrix_hash != generated.matrix_hash
    assert imported.canonical_hash == generated.canonical_hash
    assert imported.logical_x.shape == generated.logical_x.shape
    assert imported.logical_z.shape == generated.logical_z.shape


def test_code_02_03_generated_code_invariants() -> None:
    cases = (
        (surface_code(3), 18, 2),
        (surface_code(5), 50, 2),
        (color_code(3), 7, 1),
        (color_code(5), 19, 1),
    )
    for code, expected_n, expected_k in cases:
        assert (code.n, code.k) == (expected_n, expected_k)
        assert css_commutes(code.hx, code.hz)
        assert code.rank_x == gf2_rank(code.hx)
        assert code.rank_z == gf2_rank(code.hz)
        assert code.k == code.n - code.rank_x - code.rank_z
        assert code.logical_x.shape == (code.k, code.n)
        assert code.logical_z.shape == (code.k, code.n)
        assert len(code.matrix_hash) == len(code.canonical_hash) == 64
    with pytest.raises(ValueError, match="at least 2"):
        surface_code(1)
    with pytest.raises(ValueError, match="odd and at least 3"):
        color_code(4)


@pytest.mark.parametrize("sector", ["x", "z"])
def test_pair_01_03_04_provenance(
    sector: str,
    binary_sector_artifacts: dict[str, tuple[ExperimentConfig, object]],
) -> None:
    code = color_code(3)
    eligible = eligible_stabilizers(code, sector)
    assert eligible
    pair = make_adversarial_pair(
        code,
        sector=sector,
        stabilizer_index=eligible[0],
        error_rate=0.07,
        tolerance=1e-10,
    )
    checks = code.hx if sector == "x" else code.hz
    opposing = code.hz if sector == "x" else code.hx
    binary_first, binary_complement = pair.binary_errors()
    assert isinstance(pair.proof, MappingProxyType)
    assert np.array_equal(
        binary_syndrome(opposing, binary_first),
        binary_syndrome(opposing, binary_complement),
    )
    assert np.array_equal(
        pauli_syndrome(code.pauli_checks, pair.first),
        pauli_syndrome(code.pauli_checks, pair.complement),
    )
    assert np.array_equal(pair.first ^ pair.complement, pair.stabilizer)
    assert in_row_space((pair.stabilizer != 0).astype(np.uint8), checks)
    assert pair.first_weight == len(pair.first_support)
    assert pair.complement_weight == len(pair.complement_support)
    assert set(pair.first_support).isdisjoint(pair.complement_support)
    assert set(pair.first_support).union(pair.complement_support) == set(
        np.flatnonzero(pair.stabilizer)
    )
    assert pair.equal_posterior is (
        abs(pair.prior_log_ratio) <= pair.pair_tolerance
    )
    with pytest.raises(TypeError):
        pair.proof["same_syndrome"] = False

    config, artifacts = binary_sector_artifacts[sector]
    stored = artifacts.manifest["pair"]
    assert stored["first_weight"] == len(stored["first_support"])
    assert stored["complement_weight"] == len(stored["complement_support"])
    assert stored["channel_model"] == "binary_symmetric"
    assert stored["error_rate"] == config.error_rate
    assert stored["pair_tolerance"] == config.pair_tolerance
    assert stored["equal_posterior"] is (
        abs(stored["prior_log_ratio"]) <= stored["pair_tolerance"]
    )


def test_bina_01_02_03_fixed_trace_contract(
    binary_sector_artifacts: dict[str, tuple[ExperimentConfig, object]],
) -> None:
    explicit_prior = np.array([1.7, -0.4, 0.9], dtype=np.float64)
    explicit = run_binary_bp(
        np.array([[1, 1, 1]], dtype=np.uint8),
        [1],
        error_rate=None,
        channel_llr=explicit_prior,
        config=BinaryBPConfig(iterations=3, trace_mode="full"),
    )
    assert explicit.trace is not None
    assert explicit.trace.shape == (3, 3)

    early_match = run_binary_bp(
        np.array([[1, 1]], dtype=np.uint8),
        [0],
        error_rate=0.1,
        config=BinaryBPConfig(iterations=5, trace_mode="full"),
    )
    assert early_match.first_syndrome_match == 1
    assert early_match.final_state.iteration == 5
    assert early_match.trace is not None and early_match.trace.shape == (5, 2)

    code = color_code(3)
    for sector, (config, artifacts) in binary_sector_artifacts.items():
        checks = code.hz if sector == "x" else code.hx
        stored = artifacts.manifest["decoders"]["binary"]
        reproduced = run_binary_bp(
            checks,
            artifacts.manifest["pair"]["syndrome"],
            error_rate=config.error_rate,
            config=BinaryBPConfig(
                iterations=config.iterations,
                clip=config.clip,
                damping=config.damping,
                trace_mode="full",
                max_trace_bytes=config.max_trace_bytes,
            ),
        )
        assert stored["graph_hash"] == reproduced.graph_hash
        assert stored["llr_sign"] == (
            "log(P(bit=0)/P(bit=1)); negative favors an error"
        )
        assert set(stored["representatives"]) == {"first", "complement"}
        with np.load(artifacts.trace_path) as traces:
            for representative in ("first", "complement"):
                trace = traces[f"binary_{representative}_llr"]
                assert trace.shape == (config.iterations, code.n)
                assert np.array_equal(trace, reproduced.trace)
                assert (
                    stored["representatives"][representative]["iterations_completed"]
                    == config.iterations
                )


def test_diag_01_02_both_representatives(
    binary_sector_artifacts: dict[str, tuple[ExperimentConfig, object]],
) -> None:
    for config, artifacts in binary_sector_artifacts.values():
        pair = artifacts.manifest["pair"]
        stored_representatives = artifacts.manifest["decoders"]["binary"][
            "representatives"
        ]
        assert set(stored_representatives) == {"first", "complement"}
        with np.load(artifacts.trace_path) as traces:
            for representative in ("first", "complement"):
                trace = traces[f"binary_{representative}_llr"]
                diagnostics = diagnose_scalar_trace(
                    trace,
                    first_support=pair["first_support"],
                    complement_support=pair["complement_support"],
                    window=config.window,
                )
                selected = trace[-config.window :]
                expected_mean = selected.mean(axis=0)
                expected_mean_absolute = np.abs(selected).mean(axis=0)
                deviations = selected - expected_mean
                expected_rms = np.sqrt(np.mean(np.square(deviations), axis=0))
                expected_maximum = np.max(np.abs(deviations), axis=0)
                expected_flips = np.sum(
                    np.signbit(selected[1:]) != np.signbit(selected[:-1]), axis=0
                )
                even = selected[::2]
                odd = selected[1::2]
                expected_period_two = (
                    np.abs(even[: odd.shape[0]].mean(axis=0) - odd.mean(axis=0))
                    / 2.0
                )
                assert np.allclose(diagnostics.temporal_mean, expected_mean)
                assert np.allclose(
                    diagnostics.temporal_mean_absolute, expected_mean_absolute
                )
                assert np.allclose(diagnostics.rms_deviation, expected_rms)
                assert np.allclose(diagnostics.max_deviation, expected_maximum)
                assert np.array_equal(diagnostics.sign_flips, expected_flips)
                assert np.allclose(
                    diagnostics.period_two_amplitude, expected_period_two
                )
                assert set(diagnostics.support_metrics) == {
                    "first",
                    "complement",
                    "union",
                }
                assert (
                    diagnostics.summary()
                    == stored_representatives[representative]["diagnostics"]
                )


def test_phase1_public_contract_is_documented() -> None:
    readme = (REPOSITORY_ROOT / "README.md").read_text(encoding="utf-8")
    for required_text in (
        "validate --config examples/phase1_binary.toml",
        "CSSCode.from_pauli_checks",
        "matrix_hash",
        "canonical_hash",
        "pair_tolerance",
        "first_weight",
        "complement_weight",
        "binary_symmetric",
    ):
        assert required_text in readme


def test_phase1_requirement_evidence_matrix_is_complete() -> None:
    rows: dict[str, list[str]] = {}
    for line in EVIDENCE_MATRIX.read_text(encoding="utf-8").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if cells and cells[0] in PHASE1_REQUIREMENTS:
            assert cells[0] not in rows
            rows[cells[0]] = cells
    assert set(rows) == PHASE1_REQUIREMENTS
    assert all(len(cells) == 6 for cells in rows.values())
    assert all(cells[1] == "PASS" for cells in rows.values())
    assert all(all(cell for cell in cells[2:]) for cells in rows.values())


@pytest.fixture(scope="module")
def installed_console(tmp_path_factory: pytest.TempPathFactory) -> Path:
    uv = shutil.which("uv")
    assert uv is not None, "Phase 1 installed-console acceptance requires uv"
    environment_root = tmp_path_factory.mktemp("phase1-installed-console")
    virtual_environment = environment_root / "venv"
    _run([uv, "venv", "--python", sys.executable, str(virtual_environment)], cwd=REPOSITORY_ROOT)
    python = virtual_environment / "bin" / "python"
    _run([uv, "pip", "install", "--python", str(python), str(REPOSITORY_ROOT)], cwd=REPOSITORY_ROOT)
    console = virtual_environment / "bin" / "adversarial-errors"
    assert console.is_file()
    return console


def test_expr_01_installed_console_validate_run_summarize(installed_console: Path, tmp_path: Path) -> None:
    validation_directory = tmp_path / "validation-only"
    validation_directory.mkdir()
    validated = _run(
        [str(installed_console), "validate", "--config", str(PHASE1_CONFIG)],
        cwd=validation_directory,
    )
    resolved = json.loads(validated.stdout)
    assert resolved["schema_version"] == 1
    assert [experiment["code"] for experiment in resolved["experiments"]] == ["surface", "color"]
    assert all(experiment["distance"] == 3 for experiment in resolved["experiments"])
    assert all(experiment["decoders"] == ["binary"] for experiment in resolved["experiments"])
    assert list(validation_directory.iterdir()) == []

    output = tmp_path / "campaign"
    executed = _run(
        [str(installed_console), "run", "--config", str(PHASE1_CONFIG), "--output", str(output)],
        cwd=tmp_path,
    )
    campaign_response = json.loads(executed.stdout)
    assert len(campaign_response["runs"]) == 2
    for run in campaign_response["runs"]:
        run_directory = output / run["path"]
        manifest_path = run_directory / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        assert manifest["pair"]["equal_posterior"]
        assert all(manifest["pair"]["proof"].values())
        binary = manifest["decoders"]["binary"]
        assert set(binary["representatives"]) == {"first", "complement"}
        for representative in ("first", "complement"):
            record = binary["representatives"][representative]
            assert "first_syndrome_match" in record
            assert record["iterations_completed"] == manifest["resolved_config"]["iterations"]
            assert set(record["diagnostics"]["support_metrics"]) == {"first", "complement", "union"}
        with np.load(run_directory / "traces.npz") as traces:
            n = manifest["code"]["n"]
            iterations = manifest["resolved_config"]["iterations"]
            assert traces["binary_first_llr"].shape == (iterations, n)
            assert traces["binary_complement_llr"].shape == (iterations, n)

        summarized = _run([str(installed_console), "summarize", str(manifest_path)], cwd=tmp_path)
        summary = json.loads(summarized.stdout)
        assert summary["code"] == manifest["code"]
        assert summary["pair"] == manifest["pair"]
        assert set(summary["decoders"]["binary"]["representatives"]) == {"first", "complement"}


@pytest.mark.parametrize(
    "body",
    [
        "code = 'surface'\ndistance = 3\niterations = 2\nwindow = 3\nunknown = true\n",
        "code = 'surface'\ndistance = 3\niterations = 2\nwindow = 3\n",
    ],
)
def test_validate_config_rejects_invalid_campaign(installed_console: Path, tmp_path: Path, body: str) -> None:
    config = tmp_path / "invalid.toml"
    config.write_text(body, encoding="utf-8")
    completed = _run(
        [str(installed_console), "validate", "--config", str(config)],
        cwd=tmp_path,
        check=False,
    )
    assert completed.returncode != 0
