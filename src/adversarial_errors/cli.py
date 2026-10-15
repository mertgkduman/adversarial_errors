"""Command-line interface for validation, campaigns, summaries, and replay."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Sequence

from .experiments import load_campaign_config, replay_manifest, run_campaign, validate_suite


def _parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="adversarial-errors", description="Half-stabilizer BP/BP4 experiments")
    subcommands = parser.add_subparsers(dest="command", required=True)

    validate = subcommands.add_parser("validate", help="validate built-in code artifacts or a campaign config")
    validation_target = validate.add_mutually_exclusive_group(required=True)
    validation_target.add_argument("--suite", action="store_true", help="validate the complete v1 code suite")
    validation_target.add_argument("--config", type=Path, help="validate and print one resolved TOML campaign")

    run = subcommands.add_parser("run", help="execute a TOML experiment campaign")
    run.add_argument("--config", type=Path, required=True)
    run.add_argument("--output", type=Path, required=True)

    replay = subcommands.add_parser("replay", help="replay one resolved run manifest")
    replay.add_argument("--manifest", type=Path, required=True)
    replay.add_argument("--output", type=Path, required=True)

    summarize = subcommands.add_parser("summarize", help="print the scientific summary from a run manifest")
    summarize.add_argument("manifest", type=Path)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    arguments = _parser().parse_args(argv)
    if arguments.command == "validate":
        if arguments.config is not None:
            config = load_campaign_config(arguments.config)
            print(json.dumps(config.model_dump(mode="json"), indent=2, sort_keys=True))
            return 0
        records = validate_suite()
        print(json.dumps(records, indent=2, sort_keys=True))
        return 0 if all(record["all_checks_even"] for record in records) else 1
    if arguments.command == "run":
        campaign = run_campaign(load_campaign_config(arguments.config), arguments.output)
        print(json.dumps({"campaign": str(arguments.output / "campaign.json"), "runs": campaign["runs"]}, indent=2))
        return 0
    if arguments.command == "replay":
        comparison = replay_manifest(arguments.manifest, arguments.output)
        print(json.dumps(comparison, indent=2, sort_keys=True))
        return 0 if comparison["passed"] else 1
    manifest = json.loads(arguments.manifest.read_text(encoding="utf-8"))
    print(json.dumps({"run_id": manifest["run_id"], "code": manifest["code"], "pair": manifest["pair"], "decoders": manifest["decoders"]}, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
