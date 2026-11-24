"""Run a paired, replayable code-capacity degeneracy-channel study."""

from __future__ import annotations

import argparse
import csv
from dataclasses import dataclass
import gzip
from hashlib import sha256
import itertools
import json
import math
import os
from pathlib import Path
import subprocess
import sys
from tempfile import NamedTemporaryFile

import numpy as np

from adversarial_errors.codes import named_code
from adversarial_errors.degeneracy import PosteriorOracle
from adversarial_errors.models import CSSCode
from bp_registry.canonical import compiled as binary_kernel_module
from bp_registry.artifacts import load_artifact
from bp_registry.canonical.compiled import CompiledBinaryFlooding
from bp_registry.quaternary.compiled import CompiledBp4Graph
from bp_registry.resolution import BpFloodingPolicy, ResolutionPolicy


ROOT = Path(__file__).resolve().parents[1]
PAULI_ORDER = np.array([0, 1, 3, 2], dtype=np.uint8)
ARTIFACTS = {
    "a5": "data/artifacts/quaternary-a5.json",
    "hgp225": "data/artifacts/hgp-gallager-3-4-seed-20260923.npz",
    "b1": "data/artifacts/b1-panteleev-kalachev-v3.npz",
    "bb72": "data/artifacts/bb72-css.json",
    "gross": "data/artifacts/selected-css.json",
    "lp-tanner": "data/reproductions/panteleev-2012-04068-lifted-product/code.npz",
}
DEFAULT_CODES = ("color", "surface", "bb72", "gross", "bb108", "4d-toric", "a5", "hgp225", "b1", "lp-tanner")
CHANNELS = ("x_bsc", "depolarizing")


@dataclass(frozen=True)
class Policy:
    label: str
    rule: str = "sum_product"
    damping: float = 0.
    alpha: float = 1.

    def resolved(self, *, pauli):
        return BpFloodingPolicy(
            check_rule=self.rule, resolution=ResolutionPolicy(),
            damping=self.damping, alpha=self.alpha,
            hard_decision="map_pauli" if pauli else "min_llr",
            zero_syndrome_shortcut=False,
            version="bp-flooding-policy-v3" if self.rule == "sum_product" else "bp-flooding-policy-v2",
            check_stabilization="log_domain" if self.rule == "sum_product" else "exact_unity",
            product_epsilon=1e-10,
        )


GRID = (
    Policy("spa"), Policy("spa-d.2", damping=.2), Policy("spa-d.5", damping=.5),
    Policy("ms", "min_sum"), Policy("ms-d.3", "min_sum", .3),
    Policy("nms-a.75", "min_sum", 0., .75),
    Policy("nms-a.75-d.3", "min_sum", .3, .75),
)


def load_code(name, survey):
    artifact = ARTIFACTS.get(name)
    if artifact is None:
        return named_code(name), {}
    frozen = load_artifact(survey, artifact)
    code = CSSCode(name, frozen.code.hx, frozen.code.hz)
    identities = {"survey_artifact": artifact, "raw_sha256": frozen.raw_sha256,
                  "semantic_sha256": frozen.semantic_sha256}
    if name in {"bb72", "gross", "b1", "lp-tanner"}:
        local = named_code(name)
        if not np.array_equal(local.hx, code.hx) or not np.array_equal(local.hz, code.hz):
            raise ValueError(f"shared code {name} has differing ordered checks")
        identities["adversarial_matrix_sha256"] = local.matrix_hash
    return code, identities


def rand_stream(seed, code, channel, level, cohort):
    key = f"{seed}/{code}/{channel}/{level}/{cohort}".encode()
    digest = sha256(key).hexdigest()
    return np.random.default_rng(int(digest[:32], 16)), digest


def sample_iid(rng, n, p, channel, count):
    active = rng.random((count, n)) < p
    if channel == "depolarizing":
        return active * rng.integers(1, 4, size=active.shape, dtype=np.uint8)
    return active.astype(np.uint8)


def construct_challenges(code, channel, rng, count):
    """Sample structured supports separately from IID evaluation."""
    generators = code.hx if channel == "x_bsc" else code.pauli_checks
    generators = generators[np.count_nonzero(generators, axis=1) >= 2]
    rows = [np.zeros(code.n, dtype=np.uint8)]
    cohorts = ["identity"]
    for i in range(count):
        row = generators[i % len(generators)]
        positions = rng.permutation(np.flatnonzero(row))
        kind = i // 2 % 3
        occupied = len(positions) // 2 - (kind == 1)
        error = np.zeros(code.n, dtype=np.uint8)
        error[positions[:occupied]] = row[positions[:occupied]]
        if kind == 2:
            outside = np.flatnonzero(row == 0)
            if len(outside):
                error[outside[rng.integers(len(outside))]] = 1 if channel == "x_bsc" else rng.integers(1, 4)
        rows.append(error)
        cohorts.append(("half_stabilizer", "near_half", "half_with_background")[kind])
    return np.stack(rows), np.array(cohorts)


def syndromes(code, errors):
    return np.concatenate(((errors >> 1) @ code.hx.T, (errors & 1) @ code.hz.T), axis=1) & 1


def logical_labels(code, paulis):
    return np.concatenate(((paulis >> 1) @ code.logical_x.T, (paulis & 1) @ code.logical_z.T), axis=1) & 1


def evaluate(code, errors, observed, candidates, iterations):
    valid = np.all(syndromes(code, candidates) == observed, axis=1)
    same_class = ~np.any(logical_labels(code, errors ^ candidates), axis=1)
    # Independent original-space evaluation; same logical labels alone are
    # insufficient when the correction has a wrong syndrome.
    result = np.full(len(errors), "syndrome_failure", dtype=object)
    result[valid & ~same_class] = "logical_failure"
    result[valid & same_class & np.any(errors != candidates, axis=1)] = "stabilizer_equivalent"
    result[valid & np.all(errors == candidates, axis=1)] = "exact_representative"
    return result, np.asarray(iterations)


def is_failure(values):
    return np.isin(values, ("syndrome_failure", "logical_failure"))


def prepared_decoder(code, channel, p, policy, pauli):
    if pauli:
        resolved = policy.resolved(pauli=True)
        if channel == "depolarizing":
            row = [1-p, p/3, p/3, p/3]
        else:
            # The canonical BP4 model requires strictly positive priors.
            floor = 1e-12
            row = [1-p-2*floor, p, floor, floor]
        return CompiledBp4Graph.from_working_checks(
            PAULI_ORDER[code.pauli_checks], np.tile(row, (code.n, 1)),
            rule=policy.rule, policy=resolved,
        )
    resolved = policy.resolved(pauli=False)
    args = {"rule": "spa" if policy.rule == "sum_product" else "min_sum", "policy": resolved}
    graphs = [CompiledBinaryFlooding.from_check_matrix(code.hz, **args)]
    if channel == "depolarizing":
        graphs.append(CompiledBinaryFlooding.from_check_matrix(code.hx, **args))
    return graphs


def predictions(graph, code, channel, p, observed, iterations, workers, pauli):
    if pauli:
        uniq, inverse = np.unique(observed, axis=0, return_inverse=True)
        result = graph.run_batch(uniq, max_iterations=iterations, workers=workers)
        return PAULI_ORDER[result.candidates[inverse]], result.iterations[inverse]
    split = len(code.hx)
    rate = p if channel == "x_bsc" else 2*p/3
    outputs = []
    for kernel, observations in zip(graph, (observed[:, split:], observed[:, :split])):
        uniq, inverse = np.unique(observations, axis=0, return_inverse=True)
        result = kernel.run_batch(uniq, error_rate=rate, max_iterations=iterations, workers=workers)
        outputs.append((result.candidates[inverse], result.iterations[inverse]))
    if len(outputs) == 1:
        return outputs[0]
    (x, x_work), (z, z_work) = outputs
    return x | (z << 1), x_work + z_work


def experiment_decoders(code, channel, p, train, eval_errors, iterations, workers):
    train_s, eval_s = syndromes(code, train), syndromes(code, eval_errors)
    output, tuning = {}, {}
    for family, pauli in (("bp", False), ("qbp", True)):
        graphs, score_table = {}, []
        for policy in GRID:
            graph = prepared_decoder(code, channel, p, policy, pauli)
            graphs[policy.label] = graph
            prediction, work = predictions(graph, code, channel, p, train_s, iterations, workers, pauli)
            outcomes, work = evaluate(code, train, train_s, prediction, work)
            score_table.append((int(is_failure(outcomes).sum()), int(work.sum()), policy.label))
        winner = min(score_table)[2]
        tuning[family] = {"selected": winner, "training_shots": len(train),
                          "grid": [dict(failures=f, sweeps=w, label=k) for f, w, k in score_table]}
        for label, choice in ((family, GRID[0].label), (f"{family}_tuned", winner)):
            prediction, work = predictions(graphs[choice], code, channel, p, eval_s, iterations, workers, pauli)
            outcomes, work = evaluate(code, eval_errors, eval_s, prediction, work)
            output[label] = (outcomes, work, prediction)
        pred, iters = predictions(graphs[winner], code, channel, p, train_s, iterations, workers, pauli)
        output[f"{family}_tuned_train"] = evaluate(code, train, train_s, pred, iters)[0]
        pred, iters = predictions(graphs[GRID[0].label], code, channel, p, train_s, iterations, workers, pauli)
        output[f"{family}_train"] = evaluate(code, train, train_s, pred, iters)[0]
    return output, tuning


def key_from_bits(vector):
    return np.packbits(vector, bitorder="little").tobytes().hex()


def error_id(error):
    return "".join(map(str, error.tolist()))


def gap_facts(oracle, error, p, cache, s, label):
    if oracle.exact:
        key = (key_from_bits(s), key_from_bits(label))
        if key not in cache:
            cache[key] = oracle.analyze(error, p)
        facts = cache[key]
    else:
        facts = oracle.analyze(error, p)
    return {**facts, "gap_witness_free": bool(oracle.exact),
            "weight_gap": facts["second_weight"] - facts["best_weight"]}


def confusion(mask, failures):
    tp = int(np.count_nonzero(mask & failures))
    fp = int(np.count_nonzero(mask & ~failures))
    fn = int(np.count_nonzero(~mask & failures))
    tn = int(np.count_nonzero(~mask & ~failures))
    recall = tp / (tp + fn) if tp + fn else None
    fpr = fp / (fp + tn) if fp + tn else None
    return {"tp": tp, "fp": fp, "fn": fn, "tn": tn, "recall": recall, "fpr": fpr,
            "precision": tp / (tp + fp) if tp + fp else None,
            "outside_risk": fn / (fn + tn) if fn + tn else None,
            "coverage": (tp + fp) / len(mask) if len(mask) else None,
            "jaccard": tp / (tp + fp + fn) if tp + fp + fn else None,
            "youden_j": recall-fpr if recall is not None and fpr is not None else None}


def select_cutoff(gaps, failures):
    if not len(gaps) or np.all(failures) or not np.any(failures):
        return None
    candidates = [-1, *np.unique(gaps).tolist()]
    return max(candidates, key=lambda t: (confusion(gaps <= t, failures)["youden_j"], -t))


def json_default(value):
    if isinstance(value, np.ndarray):
        return value.tolist()
    if isinstance(value, np.generic):
        return value.item()
    raise TypeError(type(value).__name__)


def dump_json(path, value):
    with NamedTemporaryFile(dir=path.parent, prefix=f".{path.name}.", mode="w", delete=False) as handle:
        temporary = Path(handle.name)
        try:
            json.dump(value, handle, default=json_default, indent=2, allow_nan=False)
            handle.write("\n")
            handle.close()
            os.replace(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)


def csv_gzip(path, rows):
    with path.open("wb") as underlying:
        with gzip.GzipFile(filename="", fileobj=underlying, mode="wb", mtime=0) as compressed:
            import io
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)


def run_stratum(code, name, channel, level, args, directory):
    p = level if channel == "x_bsc" else level * 1.5
    rng_train, train_key = rand_stream(args.seed, name, channel, level, "training")
    rng_iid, iid_key = rand_stream(args.seed, name, channel, level, "evaluation")
    rng_ch, ch_key = rand_stream(args.seed, name, channel, level, "challenge")
    if len({train_key, iid_key, ch_key}) != 3:
        raise ValueError("cohort seed collision")
    count = args.shots if code.n <= 250 else min(args.shots, args.large_shots)
    train = sample_iid(rng_train, code.n, p, channel, args.train)
    iid = sample_iid(rng_iid, code.n, p, channel, count)
    challenge, ch_types = construct_challenges(code, channel, rng_ch, args.challenges)
    errors = np.vstack((iid, challenge))
    cohorts = np.concatenate((np.full(len(iid), "iid"), ch_types))
    outcomes, tuning = experiment_decoders(code, channel, p, train, errors, args.iterations, args.workers)
    oracle = PosteriorOracle(code, channel)
    cache = {}
    observed = syndromes(code, errors)
    labels = logical_labels(code, errors)
    step = math.log((1-p) / (p if channel == "x_bsc" else p/3))
    gap_rows = [gap_facts(oracle, e, p, cache, s, label)
                for e, s, label in zip(errors, observed, labels, strict=True)]
    train_rows = [gap_facts(oracle, e, p, cache, s, label)
                  for e, s, label in zip(train, syndromes(code, train), logical_labels(code, train), strict=True)]
    cases = []
    methods = ("bp", "bp_tuned", "qbp", "qbp_tuned")
    for i, (e, s, label, cohort, facts) in enumerate(zip(errors, observed, labels, cohorts, gap_rows, strict=True)):
        row = {"code": name, "channel": channel, "physical_p": p, "cohort": cohort, "sample": i,
               "syndrome": key_from_bits(s), "logical_label": key_from_bits(label),
               "error_weight": int(np.count_nonzero(e)), "error": error_id(e),
               **{k: v for k, v in facts.items() if k not in {"best_error", "second_error", "logical_class_count"}},
               "best_error": error_id(np.array(facts["best_error"])),
               "second_error": error_id(np.array(facts["second_error"]))}
        for method in methods:
            end, work, prediction = outcomes[method]
            row[method] = end[i]
            row[f"{method}_sweeps"] = int(work[i])
            row[f"{method}_correction"] = error_id(prediction[i])
        cases.append(row)
    # CSV schemas are stable across oracle modes. Order provides cutoffs at any
    # observed gap, with logical class and sample identities kept intact.
    cases.sort(key=lambda row: (row["gap"], not row["gap_exact"], row["syndrome"], row["logical_label"], row["sample"]))
    csv_gzip(directory / "syndromes.csv.gz", cases)
    cuts = []
    for population, active in (("iid", cohorts == "iid"), ("challenge", cohorts != "iid")):
        for exact_only in (True, False):
            # The witness series has its own explicitly labelled estimand.
            take = active & np.array([r["gap_exact"] or not exact_only for r in gap_rows])
            train_take = np.array([r["gap_exact"] or not exact_only for r in train_rows])
            gaps = np.array([r["weight_gap"] for r in gap_rows])[take]
            training_gaps = np.array([r["weight_gap"] for r in train_rows])[train_take]
            if not len(gaps):
                continue
            for method in methods:
                train_fails = is_failure(outcomes[f"{method}_train"])[train_take]
                fails = is_failure(outcomes[method][0])[take]
                cutoff = select_cutoff(training_gaps, train_fails)
                grid = sorted({-1, 0, *gaps.tolist(), *([] if cutoff is None else [cutoff])})
                for t in grid:
                    cuts.append({"code": name, "channel": channel, "p": p, "population": population,
                                 "score": "certified_only" if exact_only else "candidate_inclusive",
                                 "method": method, "weight_gap_cutoff": t,
                                 "log_odds_cutoff": t*step if t >= 0 else None,
                                 "chosen_on_training": t == cutoff, "n": len(gaps),
                                 **confusion(gaps <= t, fails)})
    csv_gzip(directory / "thresholds.csv.gz", cuts)
    evidence = {
        "training_seed_sha256": train_key, "evaluation_seed_sha256": iid_key,
        "challenge_seed_sha256": ch_key, "shots": count, "challenge_cases": len(challenge),
        "p": p, "channel": channel, "gap_certified_iid": sum(r["gap_exact"] for r in gap_rows[:count]),
        "gap_certified_challenge": sum(r["gap_exact"] for r in gap_rows[count:]),
        "iterations_per_sector": args.iterations, "bp4_x_bsc_prior_floor": 1e-12,
        "tuning": tuning, "policies": [policy.resolved(pauli=True).as_evidence() for policy in GRID],
        "summary": {m: {population: {k: int(np.count_nonzero(outcomes[m][0][sel] == k))
                                      for k in sorted(set(outcomes[m][0]))}
                        for population, sel in (("iid", cohorts == "iid"), ("challenge", cohorts != "iid"))}
                    for m in methods},
    }
    if args.paths:
        from adversarial_errors.degeneracy_posterior_paths import write_path_evidence
        evidence["paths"] = write_path_evidence(directory, code, channel, p, oracle, errors, observed, cohorts,
                                                 gap_rows, outcomes, args.paths)
    dump_json(directory / "manifest.json", evidence)
    print(f"{name:10s} {channel:13s} p={p:.4g} IID={count} certified={evidence['gap_certified_iid']}", flush=True)


def parse_args():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path, default=ROOT.parent / "survey_bp")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--codes", nargs="+", default=DEFAULT_CODES)
    parser.add_argument("--levels", nargs="+", type=float, default=[.02, .06, .10])
    parser.add_argument("--channels", nargs="+", choices=CHANNELS, default=CHANNELS)
    parser.add_argument("--seed", type=int, default=261123)
    parser.add_argument("--train", type=int, default=512)
    parser.add_argument("--shots", type=int, default=2048)
    parser.add_argument("--large-shots", type=int, default=512)
    parser.add_argument("--challenges", type=int, default=48)
    parser.add_argument("--paths", type=int, default=0)
    parser.add_argument("--iterations", type=int, default=30)
    parser.add_argument("--workers", type=int, default=1)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    if any(v < 1 for v in (args.train, args.shots, args.large_shots, args.iterations, args.workers)):
        parser.error("sample sizes, iterations, and workers must be positive")
    if len({f"{x:.12g}" for x in args.levels}) != len(args.levels) or any(not 0 < x < .5 for x in args.levels):
        parser.error("levels must be unique rates in (0, 0.5)")
    return args


def survey_identity(survey):
    checkout = survey.resolve(strict=True)
    package = checkout / "src" / "bp_registry"
    loaded = Path(binary_kernel_module.__file__).resolve()
    if not loaded.is_relative_to(package):
        raise ValueError(f"bp_registry loaded from {loaded}, expected {package}. Set PYTHONPATH to that checkout's src.")
    digest = sha256()
    for path in sorted(package.rglob("*.py")):
        digest.update(path.relative_to(package).as_posix().encode())
        digest.update(b"\0")
        digest.update(sha256(path.read_bytes()).digest())
    return {
        "survey_source_revision": subprocess.check_output(
            ["git", "-C", checkout, "log", "-1", "--format=%H", "--", "src"], text=True).strip(),
        "survey_checkout_revision": subprocess.check_output(
            ["git", "-C", checkout, "rev-parse", "HEAD"], text=True).strip(),
        "survey_package_source_sha256": digest.hexdigest(),
    }


def main():
    args = parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    record = {k: str(v) if isinstance(v, Path) else list(v) if isinstance(v, tuple) else v
              for k, v in vars(args).items() if k not in {"output", "resume"}}
    record.update(survey_identity(args.survey))
    source_files = sorted((ROOT/"src/adversarial_errors").rglob("*.py"))
    record["study_source_sha256"] = {str(path.relative_to(ROOT)): sha256(path.read_bytes()).hexdigest()
        for path in [Path(__file__).resolve(), ROOT/"pyproject.toml", *source_files]}
    record["python"] = sys.version.split()[0]
    record["numpy"] = np.__version__
    run_identity = args.output / "run.json"
    if run_identity.exists():
        if not args.resume or record != json.loads(run_identity.read_text()):
            raise ValueError("existing run requires --resume and identical source and arguments")
    else:
        dump_json(run_identity, record)
    for name in args.codes:
        code, artifact = load_code(name, args.survey)
        code_output = args.output / name
        code_output.mkdir(exist_ok=True)
        code_record = {**code.validation_record(), **artifact}
        code_identity = code_output / "code.json"
        if code_identity.exists():
            if json.loads(code_identity.read_text()) != json.loads(json.dumps(code_record, default=json_default)):
                raise ValueError(f"code identity changed on resume: {name}")
        else:
            dump_json(code_identity, code_record)
        for channel, level in itertools.product(args.channels, args.levels):
            directory = code_output / channel / f"{level:.12g}"
            if (directory / "manifest.json").exists() and args.resume:
                json.loads((directory / "manifest.json").read_text())
                expected = ["syndromes.csv.gz", "thresholds.csv.gz"]
                if args.paths:
                    expected.extend(("path_trials.jsonl.gz", "path_posteriors.jsonl.gz"))
                if any(not (directory / name).is_file() for name in expected):
                    raise ValueError(f"completed stratum is missing evidence: {directory}")
                continue
            directory.mkdir(parents=True, exist_ok=True)
            run_stratum(code, name, channel, level, args, directory)


if __name__ == "__main__":
    main()
