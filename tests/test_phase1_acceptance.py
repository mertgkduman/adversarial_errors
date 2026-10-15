from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pytest


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
PHASE1_CONFIG = REPOSITORY_ROOT / "examples" / "phase1_binary.toml"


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
