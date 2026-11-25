"""Summarize exact trajectory evidence and arbitrary-interval rate coverage."""

from __future__ import annotations

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
import csv
from functools import lru_cache
import gzip
from hashlib import sha256
import io
import json
import math
from pathlib import Path
import sqlite3

import numpy as np

from adversarial_errors.degeneracy import PosteriorOracle
from adversarial_errors.degeneracy_posterior_paths import _codeword_offsets, event_posteriors
from query_posterior_similarity import METHODS, query
from run_degeneracy_channel import load_code, logical_labels, syndromes, survey_identity
from trace_exact_degeneracy import factorized_pair_log_odds, pair_probability_from_log_odds
from trace_near_tie_examples import pair_scores


AGGREGATES = ["cases", "operational_splits", "including_fixed_cap_splits",
              "valid_same_class", "valid_same_class_with_split"]


def read_json(path):
    return json.loads(path.read_text())


@lru_cache(maxsize=10)
def study_code(name, survey):
    return load_code(name, survey)[0]


def write_csv(path, rows):
    with path.open("w", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def write_jsonl(path, rows):
    with path.open("wb") as destination:
        with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8") as handle:
                for row in rows:
                    handle.write(json.dumps(row, allow_nan=False, sort_keys=True)+"\n")


def exact_normalizations(code, channel):
    stabilizer_rank = code.rank_x if channel == "x_bsc" else code.rank_x+code.rank_z
    syndrome_nullity = code.n-code.rank_z if channel == "x_bsc" else 2*code.n-stabilizer_rank
    offsets = _codeword_offsets(code, channel) if syndrome_nullity <= 16 else None
    if offsets is not None:
        return offsets, "exact_syndrome"
    if stabilizer_rank <= 18:
        oracle = PosteriorOracle(code, channel)
        return oracle.stabilizers, "exact_planted_class"
    return None, "exact_leading_pair"


def normalize_split(probabilities):
    if probabilities is None:
        return False
    if len(probabilities) != 2 or not math.isclose(sum(probabilities), 1., abs_tol=1e-10):
        raise ValueError("malformed pair probability")
    return abs(probabilities[0]-probabilities[1]) > 1e-7


def summarize_trajectory_cases(root, survey):
    rows, examples, overlays, belief_trajectories = [], [], [], []
    counts = defaultdict(Counter)
    for shard in sorted(root.iterdir()):
        manifest_path = shard/"manifest.json"
        if not manifest_path.is_file():
            raise ValueError(f"trace shard is incomplete: {shard}")
        manifest = read_json(manifest_path)
        name, channel, p = manifest["code"], manifest["channel"], float(manifest["p"])
        source_path = shard/"cases.jsonl.gz"
        if sha256(source_path.read_bytes()).hexdigest() != manifest["cases_sha256"]:
            raise ValueError(f"trajectory source checksum mismatch: {shard}")
        code = study_code(name, survey)
        offsets, support_scope = exact_normalizations(code, channel)
        seen = set()
        with gzip.open(source_path, "rt") as source:
            for line in source:
                case = json.loads(line)
                pair = np.asarray([case["first"], case["second"]], dtype=np.uint8)
                target = np.asarray(case["syndrome"], dtype=np.uint8)
                actual = syndromes(code, pair)
                labels = logical_labels(code, pair)
                if (len(pair) != 2 or np.array_equal(pair[0], pair[1]) or
                        np.count_nonzero(pair[0]) != np.count_nonzero(pair[1]) or
                        not np.all(actual == target) or not np.array_equal(labels[0], labels[1])):
                    raise ValueError(f"witness pair failed original-space proof in {shard}")
                if target.tobytes() in seen:
                    raise ValueError(f"duplicate syndrome in trace shard: {shard}")
                seen.add(target.tobytes())
                stamps = dict(code=name, channel=channel, p=p, case=case["index"],
                              syndrome=np.packbits(target, bitorder="little").tobytes().hex(),
                              source=str(source_path.relative_to(root.parent)), posterior_scope=support_scope)
                for method, trace in case["decoders"].items():
                    sweeps = trace["sweeps"]
                    first_valid = trace["first_match"]
                    limit = first_valid or len(sweeps)
                    valid_candidate = None if first_valid is None else sweeps[first_valid-1]["candidate"]
                    stable_scores = []
                    for sweep in sweeps:
                        odds = factorized_pair_log_odds(np.asarray(sweep["beliefs"]), pair, method.startswith("qbp"))
                        probability = pair_probability_from_log_odds(odds)
                        stable_scores.append(dict(iteration=sweep["iteration"], log_odds=odds, probability=probability))
                    belief_trajectories.append({**stamps, "method": method, "first_syndrome_match": first_valid,
                                                "sweeps": stable_scores})
                    eligible = [(sweep["iteration"], sweep["probability"]) for sweep in stable_scores
                                if normalize_split(sweep["probability"])]
                    live = next((item for item in eligible if item[0] <= limit), None)
                    terminal_class = check_correction(code, target, labels[0], valid_candidate)
                    row = {**stamps, "method": method, "probability_kind": "factorized_bp_marginals",
                           "first_syndrome_match": first_valid, "split_while_operating": live is not None,
                           "split_in_fixed_cap_trace": bool(eligible), "valid_same_class": terminal_class,
                           "first_split_step": None if live is None else live[0]}
                    rows.append(row)
                    if live is not None:
                        examples.append({**row, "original_pair": [.5,.5], "preferred_pair": live[1]})
                for method, trace in case["controllers"].items():
                    events = trace["events"]
                    split = next(((idx, event) for idx, event in enumerate(events)
                                  if normalize_split(event["original_pair"]["pair_conditional_probability"])), None)
                    terminal_class = check_correction(code, target, labels[0], trace["correction"])
                    row = {**stamps, "method": method,
                           "probability_kind": "effective_prior" if method == "priortilt" else "hypothetical_path_given_pair",
                           "first_syndrome_match": None, "split_while_operating": split is not None,
                           "split_in_fixed_cap_trace": split is not None, "valid_same_class": terminal_class,
                           "first_split_step": None if split is None else split[0]}
                    rows.append(row)
                    if split is not None:
                        _, event = split
                        examples.append({**row, "original_pair": [.5,.5],
                                         "preferred_pair": event["original_pair"]["pair_conditional_probability"]})
                    if offsets is not None:
                        candidates = offsets ^ pair[0]
                        for event_index, event in enumerate(events):
                            summary = event_posteriors(candidates, pair[0], code, channel, p, method,
                                                       "pauli" if method == "asced" else "x", event)
                            overlays.append({**stamps, "method": method, "event": event_index, **summary})
        if len(seen) != manifest["actual_unique_syndromes"]:
            raise ValueError(f"case count differs from receipt: {shard}")
    for row in rows:
        counter = counts[(row["code"], row["channel"], row["method"])]
        counter["cases"] += 1
        counter["operational_splits"] += row["split_while_operating"]
        counter["including_fixed_cap_splits"] += row["split_in_fixed_cap_trace"]
        counter["valid_same_class"] += row["valid_same_class"]
        counter["valid_same_class_with_split"] += row["valid_same_class"] and row["split_while_operating"]
    coverage = [dict(code=code, channel=channel, decoder=method, **{key: c[key] for key in AGGREGATES})
                for (code, channel, method), c in sorted(counts.items())]
    return rows, coverage, examples, overlays, belief_trajectories


def check_correction(code, target, label, correction):
    if correction is None:
        return False
    correction = np.asarray(correction, dtype=np.uint8)
    return bool(np.array_equal(syndromes(code, correction[None,:])[0], target) and
                np.array_equal(logical_labels(code, correction[None,:])[0], label))


def summarize_controlled_traces(root, survey, codes):
    examples, splitter_coverage, splitter_witnesses = [], [], []
    for name in sorted(codes):
        code = study_code(name, survey)
        near = root/"near-tie"/name
        archive = root/"near-trajectories"/name
        trace_file = archive/"examples.jsonl.gz"
        manifest = read_json(archive/"manifest.json")
        source_manifest = read_json(near/"manifest.json")
        if (manifest["code"] != name or manifest["source_sha256"] != source_manifest["sha256"]
                or sha256(trace_file.read_bytes()).hexdigest() != manifest["examples_sha256"]):
            raise ValueError(f"invalid controlled trajectory provenance: {name}")
        with gzip.open(near/"near-ties.csv.gz", "rt", newline="") as handle:
            raw = {int(row["sample"]):row for row in csv.DictReader(handle)}
        seen = defaultdict(set)
        with gzip.open(trace_file, "rt") as handle:
            for line in handle:
                case = json.loads(line)
                method, case_id = case["method"], case["case"]
                source = raw[case["source_sample"]]
                pair = np.asarray([case["first"],case["second"]], dtype=np.uint8)
                target = np.asarray(case["syndrome"], dtype=np.uint8)
                labels = logical_labels(code, pair)
                same_class = check_correction(code, target, labels[0], case["correction"])
                gap = (pair[1].astype(int)-pair[0]) @ np.asarray(case["prior_llrs"])
                if (case_id in seen[method] or int(source["case"]) != case_id
                        or not math.isclose(gap, float(source["gap"]), rel_tol=1e-9, abs_tol=1e-12)
                        or not np.all(syndromes(code, pair) == target) or not np.array_equal(labels[0],labels[1])
                        or case["replayed_outcome"] != source[method]
                        or same_class != (source[method] in {"exact_representative","stabilizer_equivalent"})):
                    raise ValueError(f"controlled replay failed audit: {name}/{method}/{case_id}")
                seen[method].add(case_id)
                initial = case["initial_pair_first_probability"]
                if initial <= .5 or not math.isclose(initial, 1/(1+float(source["similarity"])), abs_tol=1e-12):
                    raise ValueError(f"controlled physical split inconsistent: {name}/{method}/{case_id}")
                key = "factorized_pair_first" if "sweeps" in case else "pair_first_conditional_probability"
                records = case.get("sweeps", case.get("events", []))
                if "sweeps" in case:
                    for record in records:
                        record.update(pair_scores(np.asarray(record["beliefs"]),
                                                  dict(first=pair[0], second=pair[1]), method.startswith("qbp")))
                probabilities = [record[key] for record in records if record[key] is not None]
                examples.append(dict(
                    code=name, decoder=method, case=case_id, sample=case["source_sample"],
                    similarity=case["source_similarity"], initial_first_probability=initial,
                    first_updated_probability=probabilities[0] if probabilities else None,
                    last_updated_probability=probabilities[-1] if probabilities else None,
                    live_unequal_pair=any(abs(value-.5) > 5e-8 for value in probabilities),
                    moved_under_decoder=any(abs(value-initial) > 5e-8 for value in probabilities),
                    outcome=source[method], same_class=same_class,
                    source=str(trace_file.relative_to(root)),
                ))
        for method in METHODS:
            if len(seen[method]) != 3 or manifest["counts"][method]["selected"] != 3:
                raise ValueError(f"expected three controlled examples for {name}/{method}")

        archived_splitters = root/"splitter-targets"/name
        receipt = read_json(archived_splitters/"manifest.json")
        pairs_found = set()
        fixed, same_class = 0, 0
        with gzip.open(archived_splitters/"cases.jsonl.gz", "rt") as handle:
            for line in handle:
                case = json.loads(line)
                pair = np.asarray([case["pair"]["first"],case["pair"]["second"]], dtype=np.uint8)
                target = np.asarray(case["syndrome"], dtype=np.uint8)
                labels = logical_labels(code, pair)
                result = case["controllers"]["asced"]
                path_pairs = [event["original_pair"] for event in result["events"]]
                signatures = [tuple(pair_prob["pair_conditional_probability"] or ()) for pair_prob in path_pairs]
                if (target.tobytes() in pairs_found or not np.all(syndromes(code, pair) == target)
                        or not np.array_equal(labels[0], labels[1])
                        or np.count_nonzero(pair[0]) != np.count_nonzero(pair[1])
                        or len(path_pairs) != 4 or signatures.count((1.,0.)) != 1 or signatures.count((0.,1.)) != 1
                        or len([signature for signature in signatures if not signature]) != 2):
                    raise ValueError(f"fixed splitter partition failed audit: {name}")
                pairs_found.add(target.tobytes())
                splitter_witnesses.append((name,"asced",np.packbits(target,bitorder="little").tobytes().hex()))
                fixed += check_correction(code, target, labels[0], result["correction"])
                for event in result["events"]:
                    passed = check_correction(code, target, labels[0], event["candidate"])
                    if passed and normalize_split(event["original_pair"]["pair_conditional_probability"]):
                        same_class += 1
        if len(pairs_found) != receipt["count"] or len(pairs_found) < 2:
            raise ValueError(f"fixed splitter coverage mismatch: {name}")
        splitter_coverage.append(dict(code=name, tied_pairs=len(pairs_found), separated_pairs=len(pairs_found),
                                      selected_same_class=fixed, separated_same_class_paths=same_class,
                                      scalar_differential_cases=receipt["scalar_differential_cases"],
                                      scalar_selection_disagreements=receipt["scalar_selection_disagreements"]))
    return examples, splitter_coverage, splitter_witnesses


def summarize_preserved_ties(root, survey, codes):
    summary, witnesses = [], []
    for name in sorted(codes):
        code = study_code(name, survey)
        directory = root/"preserved-ties"/name
        receipt = read_json(directory/"manifest.json")
        source = directory/"cases.jsonl.gz"
        if sha256(source.read_bytes()).hexdigest() != receipt["cases_sha256"]:
            raise ValueError(f"preserved-tie checksum mismatch: {name}")
        counts, successful, seen = Counter(), Counter(), set()
        with gzip.open(source, "rt") as handle:
            for line in handle:
                case = json.loads(line)
                pair = np.asarray([case["first"],case["second"]], dtype=np.uint8)
                target = np.asarray(case["syndrome"], dtype=np.uint8)
                syndrome = np.packbits(target, bitorder="little").tobytes().hex()
                labels = logical_labels(code,pair)
                support = (pair[0] | pair[1]) != 0
                llrs = np.asarray(case["prior_llrs"])
                base = math.log((1-receipt["basis_p"])/receipt["basis_p"])
                if (syndrome in seen or not np.all(syndromes(code,pair) == target)
                        or not np.array_equal(labels[0],labels[1]) or case["physical_pair_first"] != .5
                        or np.count_nonzero(pair[0]) != np.count_nonzero(pair[1])
                        or not np.all(llrs[support] == base) or not np.all(llrs[~support] >= base)):
                    raise ValueError(f"preserved physical tie did not validate: {name}")
                seen.add(syndrome)
                for method, entry in case["methods"].items():
                    same_class = check_correction(code,target,labels[0],entry["correction"])
                    if same_class != (entry["outcome"] in {"exact_representative","stabilizer_equivalent"}):
                        raise ValueError(f"incorrect preserved-tie outcome: {name}/{method}")
                    key = entry["record_probability"]
                    events = [record[key] for record in entry["records"] if record[key] is not None]
                    split = next((value for value in events if abs(value-.5) > 5e-8), None)
                    if (split is not None) != entry["split"]:
                        raise ValueError(f"incorrect preserved-tie split: {name}/{method}")
                    counts[method] += split is not None
                    successful[method] += split is not None and same_class
                    if split is not None:
                        witnesses.append(dict(code=name,decoder=method,case=case["case"],syndrome=syndrome,
                                              physical_pair_first=.5, first_separated_probability=split,
                                              valid_same_class=same_class,source=str(source.relative_to(root))))
        if len(seen) != receipt["cases"] or dict(counts) != receipt["split_counts"]:
            raise ValueError(f"preserved-tie coverage differs from receipt: {name}")
        for method in METHODS:
            summary.append(dict(code=name, decoder=method, cases=len(seen), live_splits=counts[method],
                                valid_same_class_with_split=successful[method]))
    return summary, witnesses


def summarize_color_controllers(root, survey):
    directory = root/"color-controller-ties"
    receipt = read_json(directory/"manifest.json")
    source = directory/"cases.jsonl.gz"
    if sha256(source.read_bytes()).hexdigest() != receipt["cases_sha256"]:
        raise ValueError("color controller checksum mismatch")
    code = study_code("color", survey)
    rows, seen, counts = [], set(), Counter()
    with gzip.open(source, "rt") as handle:
        for line in handle:
            case = json.loads(line)
            pair = np.asarray([case["first"],case["second"]],dtype=np.uint8)
            target = np.asarray(case["syndrome"],dtype=np.uint8)
            syndrome = np.packbits(target,bitorder="little").tobytes().hex()
            labels = logical_labels(code,pair)
            support = (pair[0] | pair[1]) != 0
            prior = np.asarray(case["prior_llrs"])
            p, method = case["p"], case["method"]
            base = math.log((1-p)/p)
            events = (event["pair_first_conditional_probability"] for event in case["events"])
            split = next((value for value in events if value is not None and abs(value-.5)>5e-8),None)
            if ((method,syndrome) in seen or not np.all(syndromes(code,pair) == target)
                    or not np.array_equal(labels[0],labels[1]) or case["initial_pair_first_probability"] != .5
                    or np.count_nonzero(pair[0]) != np.count_nonzero(pair[1]) or split is None
                    or not np.all(prior[support] == base) or not np.all(prior[~support] >= base)):
                raise ValueError(f"invalid color controller tie: {method}/{syndrome}")
            seen.add((method,syndrome))
            counts[method] += 1
            same_class = check_correction(code,target,labels[0],case["correction"])
            if same_class != (case["outcome"] in {"exact_representative","stabilizer_equivalent"}):
                raise ValueError(f"invalid color controller outcome: {method}/{syndrome}")
            rows.append(dict(code="color",decoder=method,syndrome=syndrome,base_p=p,case=case["case"],
                             initial_pair_first_probability=.5,first_separated_probability=split,
                             valid_same_class=same_class,source=str(source.relative_to(root))))
    if dict(counts) != receipt["split_counts"] or any(counts[method] < 2 for method in ("beam","priortilt")):
        raise ValueError("color controller split counts do not reconcile")
    return rows


def report_intervals(index):
    examples = []
    with sqlite3.connect(index.resolve().as_uri()+"?mode=ro", uri=True) as db:
        dimensions = db.execute("SELECT DISTINCT population,code,channel,decoder FROM cell ORDER BY 1,2,3,4").fetchall()
        for population, code, channel, decoder in dimensions:
            bounds = ((.35,.50),(.50,.75),(.75,.90),(.90,.91),(.95,.96),(.98,.99),(.99,1.)) if channel == "x_product" else (
                (0.,.01),(.01,.03),(.03,.05),(.05,.10),(.90,.99),(1.,1.))
            for low, high in bounds:
                entry = query(db, population=population, code=code, channel=channel, decoder=decoder,
                              axis="similarity", low=low, high=high)
                examples.append(dict(population=population, code=code, channel=channel, decoder=decoder,
                                     low=low, high=high, rate_nodes=entry["physical_rate_nodes"],
                                     **entry["definitely_inside"],
                                     unresolved=entry["unresolved_membership"]["shots"],
                                     candidate_shots=entry["candidate_estimate_inside"]["shots"],
                                     candidate_rate=entry["candidate_estimate_inside"]["failure_rate"],
                                     lower_rate=entry["gap_identification_failure_rate"][0],
                                     upper_rate=entry["gap_identification_failure_rate"][1],
                                     exact_scores=entry["distinct_exact_scores_inside"]))
        dense = db.execute("SELECT COUNT(*),SUM(rows) FROM input WHERE population='dense'").fetchone()
        advanced = db.execute("SELECT COUNT(*),SUM(rows) FROM input WHERE population='advanced_iid'").fetchone()
        near = db.execute("SELECT COUNT(*),SUM(rows) FROM input WHERE population='near_tie'").fetchone()
        certification = db.execute("""SELECT population,SUM(n),SUM(CASE WHEN lo=hi THEN n ELSE 0 END)
                                      FROM cell WHERE population IN ('dense','reference') AND decoder='bp'
                                      GROUP BY population""").fetchall()
    return examples, dense, advanced, near, {population: (n, exact) for population,n,exact in certification}


def export_exact_bins(root):
    edges = [i/1000 for i in range(350,1001)]
    bins = defaultdict(Counter)
    with sqlite3.connect((root/"similarity.sqlite").resolve().as_uri()+"?mode=ro", uri=True) as db:
        reads = db.execute("""SELECT code,decoder,lo,hi,n,syndrome_failure,logical_failure
                              FROM cell WHERE population='near_tie' AND channel='x_product'""")
        for code, decoder, lower, upper, n, syndrome, logical in reads:
            score = math.exp(-lower)
            if lower != upper or not edges[0] <= score < edges[-1]:
                raise ValueError("exact-bin input has a nonexact or out-of-range similarity")
            i = bisect_right(edges, score)-1
            bins[(code,decoder)].update({(i,"n"):n, (i,"s"):syndrome, (i,"l"):logical})
    fields = ("code","decoder","low","high","shots","syndrome_failures","logical_failures","failure_rate")
    with (root/"near-tie-bins-0.001.csv.gz").open("wb") as destination:
        with gzip.GzipFile(filename="", fileobj=destination, mode="wb", mtime=0) as compressed:
            with io.TextIOWrapper(compressed, encoding="utf-8", newline="") as handle:
                writer = csv.writer(handle, lineterminator="\n")
                writer.writerow(fields)
                for (code,decoder), counts in sorted(bins.items()):
                    for i, (lo,hi) in enumerate(zip(edges[:-1],edges[1:],strict=True)):
                        n, syndrome, logical = (counts[(i,key)] for key in ("n","s","l"))
                        writer.writerow((code,decoder,lo,hi,n,syndrome,logical,(syndrome+logical)/n if n else None))
    return bins, edges


def plot_exact_bins(root, bins, edges):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, axes = plt.subplots(2, 2, figsize=(9, 6.5), sharex=True, sharey=True, layout="constrained")
    for axis, code in zip(axes.flat, ("surface","bb72","gross","b1"), strict=True):
        for decoder, label, marker in zip(METHODS[:4], ("BP","Tuned BP","Q-BP","Tuned Q-BP"),
                                          ("o","^","x","s"), strict=True):
            counts = bins[(code,decoder)]
            x, y = [], []
            for i in range(0, len(edges)-1, 25):
                n = sum(counts[(j,"n")] for j in range(i,i+25))
                if n:
                    failures = sum(counts[(j,k)] for j in range(i,i+25) for k in ("s","l"))
                    x.append((edges[i]+edges[i+25])/2)
                    y.append(failures/n)
            axis.scatter(x, y, s=18, marker=marker, alpha=.75, label=label)
        axis.set_title(code)
        axis.set_ylim(-.05,1.05)
        axis.grid(axis="y", color="#cccccc", linewidth=.6)
    fig.legend(*axes[0,0].get_legend_handles_labels(), ncols=4, loc="outside upper center", frameon=False)
    fig.supxlabel("Exact posterior similarity")
    fig.supylabel("Empirical decoding failure rate")
    fig.savefig(root/"near-tie-rates.png", dpi=160)
    plt.close(fig)


def render(summary, intervals, coverage, dense, advanced, near, certification, overlay_n, controlled,
           splitters, splitter_witnesses, preserved, preserved_witnesses, color_controllers):
    all_splits = defaultdict(Counter)
    unique_splits = defaultdict(set)
    for row in coverage:
        key = row["code"], row["decoder"]
        all_splits[key].update({field: row[field] for field in AGGREGATES})
    for row in summary:
        if row["split_while_operating"]:
            unique_splits[(row["code"],row["method"])].add(row["syndrome"])
    gaps = [(key, len(unique_splits[key])) for key in all_splits if len(unique_splits[key]) < 2]
    slots = len({(row["code"], row["channel"], row["case"]) for row in summary})
    yield "# Posterior similarity and exact decoder trajectories"
    yield ""
    yield (f"The extension recorded **{slots:,} code/channel/case slots** across "
           f"**{len({r['code'] for r in summary})} codes**, with **{len(summary):,} decoder-trials** "
           f"and **{overlay_n:,} full-syndrome or full-class posterior events**. "
           "Every input pair consists of globally leading, tied representatives of its injected class.")
    yield ""
    yield "## Range estimates"
    yield ""
    yield (f"The dense population contains **{dense[1]:,} IID draws** from **{dense[0]:,} rate strata**. "
           f"The archived-node-seeded advanced subset contains **{advanced[1]:,} draws** across **{advanced[0]:,} strata**. "
           f"The continuous near-tie challenge contains **{near[1]:,} exact-gap trials**.")
    dense_total, dense_exact = certification["dense"]
    yield (f"Exact gap certification covers {dense_exact:,} of the {dense_total:,} dense IID draws "
           f"({dense_exact/dense_total:.1%}). The remaining draws retain rigorous gap intervals.")
    yield ""
    yield ("Similarity is runner-up probability divided by best-representative probability. A value of one is a tie. "
           "At a fixed homogeneous rate, available scores occupy a discrete lattice. The dense experiment supplies "
           "81 physical-rate nodes per law and code. Its aggregate is a prespecified rate mixture. "
           "The separate heterogeneous X-only challenge gives continuously spaced exact similarities from 0.35 to 1 "
           "at a nominal reference rate of 6%. Its rate applies to the selected exact cosets and recorded prior construction.")
    yield ""
    yield ("Query any interval using the [range index](similarity.sqlite) and the command in [README](README.md). "
           "The output includes the proven member counts, unresolved memberships, separate syndrome and logical errors, "
           "and sharp empirical bounds from the retained intervals. Empty intervals have an undefined rate.")
    yield ("The [0.001-wide bin table](near-tie-bins-0.001.csv.gz) includes every empty bin. "
           "The [four-code plot](near-tie-rates.png) uses wider 0.025 bins for display.")
    yield ""
    yield "| Code | Decoder | Population | Similarity interval | Proven shots | Failures | Proven-member rate | Unresolved |"
    yield "| --- | --- | --- | --- | ---: | ---: | ---: | ---: |"
    for row in intervals:
        if (row["code"] in {"color","bb72","lp-tanner"} and row["channel"] == "x_product"
                and row["low"] in {.90,.98} and row["decoder"] in {"bp","qbp_tuned","asced"}):
            rate = "undefined" if row["failure_rate"] is None else f"{row['failure_rate']:.1%}"
            yield (f"| {row['code']} | {row['decoder']} | exact near-tie | "
                   f"{row['low']:.2f}–{row['high']:.2f} | {row['shots']} | {row['failures']} | {rate} | {row['unresolved']} |")
    yield ""
    yield "## Where the traced decoders broke a tie"
    yield ""
    yield ("For BP and Q-BP, the recorded separation is in the product of the decoder's per-qubit marginals. "
           "A split during the operational trace precedes or coincides with its first valid syndrome. "
           "The full fixed-cap trace is retained separately. For beam and aSCED, probability is conditioned "
           "on the visited hypothesis. PriorTilt uses the effective prior of the recorded round. "
           "The original physical pair remains tied throughout the uniform-prior trace.")
    yield ""
    yield ("The coverage table distinguishes any live split from a live split accompanied by a syndrome-valid "
           "correction in the injected logical class. Each count uses distinct observed syndromes within channel and code. "
           "The two physical channels can contain the same underlying pair.")
    yield ""
    yield "| Code | Decoder | Cases across channels | Live splits | Distinct splitting syndromes | Valid same-class with split |"
    yield "| --- | --- | ---: | ---: | ---: | ---: |"
    for (code, method), result in sorted(all_splits.items()):
        yield (f"| {code} | {method} | {result['cases']} | {result['operational_splits']} | "
               f"{len(unique_splits[(code,method)])} | {result['valid_same_class_with_split']} |")
    yield ""
    if gaps:
        yield "The following cells produced fewer than two live splits in the uniform-prior trace sample."
        for (code, method), count in gaps:
            yield f"- {code}, {method} ({count})"
    else:
        yield "Every code and method produced at least two live splits in the uniform-prior trace sample."
    yield ""
    yield "## Decoder separation with an exact physical tie"
    yield ""
    sub_cohort = sum(row["cases"] for row in preserved if row["decoder"] == "bp")
    yield (f"{sub_cohort} additional exact pairs were replayed with heterogeneous priors. The experiment only "
           "increases log costs outside the union of the two tied supports. It leaves their physical odds equal "
           "and preserves their joint minimum within the logical class. The recorded soft or path separation "
           "therefore comes from decoding under those priors.")
    yield ""
    combined = defaultdict(set, {key:set(value) for key,value in unique_splits.items()})
    for row in preserved_witnesses + color_controllers:
        combined[(row["code"],row["decoder"])].add(row["syndrome"])
    for code, method, syndrome in splitter_witnesses:
        combined[(code,method)].add(syndrome)
    yield "| Code | BP | Tuned BP | Q-BP | Tuned Q-BP | Beam | aSCED | PriorTilt |"
    yield "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"
    for code in sorted({row["code"] for row in preserved}):
        counts = [len(combined[(code,method)]) for method in METHODS]
        yield f"| {code} | " + " | ".join(str(value) for value in counts) + " |"
    yield ""
    yield ("The table counts distinct splitting syndromes across the uniform, tie-preserving, and fixed-aSCED-splitter "
           "cohorts. For Steane, the ordinary trajectory cohorts did not give multiple Beam or PriorTilt splits. "
           "A separate prior-profile search retained the first separation per syndrome. The searched base rates ran from .06 to .49, "
           "with additional positive costs outside the pair support. This search supplies examples of the mechanisms at stronger "
           "noise levels and gives no estimate of their frequency.")
    yield ""
    yield ("The [Steane controller witness table](color-controller-splits.csv) records the actual base rate, "
           "first separated probability, and logical outcome for each case.")
    yield ""
    yield "## Controlled breaks and fixed aSCED splitter tests"
    yield ""
    controlled_ok = sum(row["same_class"] for row in controlled)
    controlled_live = sum(row["live_unequal_pair"] for row in controlled)
    yield (f"The controlled product-prior replay contains **{len(controlled):,} trajectories**, three distinct "
           f"source cases per code and method. Starting at the uniform physical tie, the recorded prior changes the exact "
           f"pair odds before decoding. {controlled_live:,} trajectories exhibit an unequal decoder pair score or path "
           f"conditional during execution and {controlled_ok:,} return a valid correction in the planted class.")
    yield ""
    yield "| Code | Decoder | Controlled traces | Unequal during execution | Probability moved from physical prior | Successful correction |"
    yield "| --- | --- | ---: | ---: | ---: | ---: |"
    grouped = defaultdict(Counter)
    for row in controlled:
        grouped[(row["code"], row["decoder"])].update(
            cases=1, unequal=row["live_unequal_pair"], moved=row["moved_under_decoder"], successes=row["same_class"])
    for (code,decoder), counts in sorted(grouped.items()):
        yield (f"| {code} | {decoder} | {counts['cases']} | {counts['unequal']} | "
               f"{counts['moved']} | {counts['successes']} |")
    yield ""
    separated = sum(row["separated_pairs"] for row in splitters)
    selected = sum(row["selected_same_class"] for row in splitters)
    yield (f"A separate cohort selected **{separated:,} exact ties** for which the fixed canonical aSCED "
           "splitter assigns the two representatives to different paths. For every case, those two paths give "
           f"opposite point masses conditional on the pair. aSCED's selected correction succeeds on {selected:,} "
           "cases. This cohort conditions on splitter overlap by construction.")
    yield ""
    yield ("[Per-channel coverage](trajectory-coverage.csv) · [Recorded split examples](split-examples.jsonl.gz) · "
           "[Complete pair-belief trajectories](pair-belief-trajectories.jsonl.gz) · "
           "[Exact normalized path overlays](exact-normalized-paths.jsonl.gz) · [Controlled replay outcomes](controlled-traces.csv) · "
           "[Fixed splitter outcomes](splitter-coverage.csv) · [Tie-preserving coverage](preserved-tie-coverage.csv) · "
           "[Tie-preserving witnesses](preserved-tie-witnesses.jsonl.gz) · [Range examples](range-examples.csv)")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("root", type=Path)
    parser.add_argument("--survey", type=Path, required=True)
    args = parser.parse_args()
    survey_identity(args.survey)
    trajectory_root = args.root/"trajectories"
    summary, coverage, examples, overlays, belief_trajectories = summarize_trajectory_cases(trajectory_root, args.survey)
    codes = {row["code"] for row in summary}
    controlled, splitters, splitter_witnesses = summarize_controlled_traces(args.root, args.survey, codes)
    preserved, preserved_witnesses = summarize_preserved_ties(args.root, args.survey, codes)
    color_controllers = summarize_color_controllers(args.root, args.survey)
    intervals, dense, advanced, near, certification = report_intervals(args.root/"similarity.sqlite")
    write_csv(args.root/"trajectory-coverage.csv", coverage)
    write_csv(args.root/"trajectory-cases.csv", summary)
    write_csv(args.root/"range-examples.csv", intervals)
    write_csv(args.root/"controlled-traces.csv", controlled)
    write_csv(args.root/"splitter-coverage.csv", splitters)
    write_csv(args.root/"preserved-tie-coverage.csv", preserved)
    write_csv(args.root/"color-controller-splits.csv", color_controllers)
    write_jsonl(args.root/"split-examples.jsonl.gz", examples)
    write_jsonl(args.root/"exact-normalized-paths.jsonl.gz", overlays)
    write_jsonl(args.root/"pair-belief-trajectories.jsonl.gz", belief_trajectories)
    write_jsonl(args.root/"preserved-tie-witnesses.jsonl.gz", preserved_witnesses)
    plot_exact_bins(args.root, *export_exact_bins(args.root))
    report = "\n".join(render(summary, intervals, coverage, dense, advanced, near, certification,
                              len(overlays), controlled, splitters, splitter_witnesses, preserved, preserved_witnesses,
                              color_controllers))+"\n"
    (args.root/"REPORT.md").write_text(report)
    print(len(summary), len(coverage), len(examples), len(overlays), dense, advanced, near)


if __name__ == "__main__":
    main()
