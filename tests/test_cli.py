import json

from adversarial_errors.cli import main


def test_validate_suite_cli(capsys) -> None:
    assert main(["validate", "--suite"]) == 0
    records = json.loads(capsys.readouterr().out)
    assert [record["n"] for record in records] == [18, 7, 72, 144]
    assert all(record["all_checks_even"] for record in records)


def test_run_campaign_cli(tmp_path, capsys) -> None:
    config = tmp_path / "campaign.toml"
    config.write_text(
        """
schema_version = 1
[[experiments]]
name = "small"
code = "surface"
distance = 2
iterations = 2
window = 2
decoders = ["binary", "bp4"]
""".strip()
        + "\n"
    )
    output = tmp_path / "output"
    assert main(["run", "--config", str(config), "--output", str(output)]) == 0
    response = json.loads(capsys.readouterr().out)
    assert (output / "campaign.json").exists()
    assert len(response["runs"]) == 1
    assert (output / response["runs"][0]["path"] / "manifest.json").exists()
