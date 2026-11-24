"""Certify same-logical-class leading representatives with bounded MILP solves."""
from __future__ import annotations

import argparse
import csv
import gzip
import math
from pathlib import Path

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import lil_matrix, vstack

from run_degeneracy_channel import ROOT, load_code, logical_labels, syndromes


def certify(code, channel, error, timeout=0.5):
    """Optimize distinct physical representatives subject to exact coset constraints."""
    error = np.asarray(error, dtype=np.uint8)
    labels = (0, 1) if channel == "x_bsc" else (0, 1, 2, 3)
    n, q = code.n, len(labels)
    checks = np.vstack((code.pauli_checks, code.logical_x, 2 * code.logical_z))
    # Symplectic parity determines syndrome and logical action simultaneously.
    parity = (((error & 1) @ ((checks >> 1) & 1).T +
               ((error >> 1) & 1) @ (checks & 1).T) & 1).astype(int)
    m = len(checks)
    matrix = lil_matrix((n + m, n * q + m), dtype=float)
    for variable in range(n):
        matrix[variable, variable*q:(variable+1)*q] = 1
        for j, label in enumerate(labels):
            column = variable*q+j
            matrix[n:, column] = ((label & 1) * ((checks[:, variable] >> 1) & 1) +
                                   ((label >> 1) & 1) * (checks[:, variable] & 1)) & 1
    for i in range(m):
        matrix[n+i, n*q+i] = -2
    bounds = Bounds(np.zeros(n*q+m), np.r_[np.ones(n*q), np.full(m, n)])
    integrality = np.ones(n*q+m, dtype=np.uint8)
    objective = np.r_[np.tile([int(x != 0) for x in labels], n), np.zeros(m)]
    rhs = np.r_[np.ones(n), parity]
    constraints = LinearConstraint(matrix.tocsr(), rhs, rhs)
    options = {"time_limit": timeout, "mip_rel_gap": 0}
    first = milp(objective, integrality=integrality, bounds=bounds, constraints=constraints, options=options)

    def witness(result):
        if result.x is None:
            return None
        selected = np.argmax(result.x[:n*q].reshape(n, q), axis=1)
        value = np.array([labels[j] for j in selected], dtype=np.uint8)
        pair = np.stack((error, value))
        if np.any(np.diff(syndromes(code, pair), axis=0)) or np.any(np.diff(logical_labels(code, pair), axis=0)):
            raise RuntimeError("MILP witness failed independent syndrome and logical verification")
        if abs(np.count_nonzero(value) - result.fun) > 1e-5:
            raise RuntimeError("MILP witness disagrees with solver objective")
        return value

    best = witness(first)
    if best is None:
        return first, None, None, None
    exclusion = lil_matrix((1, n*q+m), dtype=float)
    for i, value in enumerate(best):
        exclusion[0, i*q+labels.index(int(value))] = 1
    second_matrix = vstack((matrix.tocsr(), exclusion.tocsr()), format="csr")
    second_constraint = LinearConstraint(second_matrix, np.r_[rhs, -np.inf], np.r_[rhs, n-1])
    second = milp(objective, integrality=integrality, bounds=bounds, constraints=second_constraint, options=options)
    runner_up = witness(second)
    if runner_up is not None and np.array_equal(best, runner_up):
        raise RuntimeError("runner-up equals first representative")
    return first, best, second, runner_up


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("directories", type=Path, nargs="+")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--per-stratum", type=int, default=8)
    parser.add_argument("--timeout", type=float, default=0.5)
    parser.add_argument("--survey", type=Path, default=ROOT.parent / "survey_bp")
    args = parser.parse_args()
    if args.per_stratum < 1 or args.timeout <= 0:
        parser.error("positive sample and time limits are required")
    output, codes = [], {}
    for directory in args.directories:
        files = [directory] if directory.name == "syndromes.csv.gz" else sorted(directory.rglob("syndromes.csv.gz"))
        for file in files:
            with gzip.open(file, "rt", newline="") as handle:
                rows = [r for r in csv.DictReader(handle) if r["gap_exact"].lower() == "false"]
            if not rows:
                continue
            # Alternate failure and success rows, taking evenly spaced gap ranks
            # within each group to preserve both tails when groups are present.
            def failed(row):
                return any(row.get(key) in {"syndrome_failure", "logical_failure"}
                           for key in ("bp", "bp_tuned", "qbp", "qbp_tuned"))
            groups = [[i for i, row in enumerate(rows) if failed(row) == flag] for flag in (True, False)]
            selected = []
            quotas = ((args.per_stratum + 1) // 2, args.per_stratum // 2)
            for group, quota in zip(groups, quotas, strict=True):
                if group and quota:
                    selected.extend(group[i] for i in np.unique(np.linspace(0, len(group)-1, min(quota, len(group)), dtype=int)))
            if len(selected) < min(args.per_stratum, len(rows)):
                selected.extend(i for i in range(len(rows)) if i not in selected)
            indices = sorted(selected[:args.per_stratum])
            name = rows[0]["code"]
            if name not in codes:
                codes[name], _ = load_code(name, args.survey)
            code = codes[name]
            for index in indices:
                row = rows[index]
                error = np.array([int(c) for c in row["error"]], dtype=np.uint8)
                first, best, second, runner_up = certify(code, row["channel"], error, args.timeout)
                if first.status == 0 and int(row["best_weight"]) < int(first.fun + 0.5):
                    raise RuntimeError("catalogue witness better than certified optimum")
                exact = first.status == 0 and second is not None and second.status == 0
                if exact and (int(row["best_weight"]) < int(first.fun + 0.5) or
                              int(row["second_weight"]) < int(second.fun + 0.5)):
                    raise RuntimeError("catalogue witness contradicts MILP certification")
                record = {key: row[key] for key in ("code", "channel", "physical_p", "cohort", "sample", "syndrome", "logical_label", "error", "gap", "gap_exact", "best_weight", "second_weight")}
                record.update({"source": str(file), "selection": "failure_and_success_evenly_spaced_uncertified_gaps", "any_failure": failed(row), "timeout_seconds": args.timeout,
                               "first_status": first.status, "first_bound": getattr(first, "mip_dual_bound", None),
                               "first_weight": None if best is None else int(np.count_nonzero(best)),
                               "first_witness": None if best is None else "".join(map(str, best)),
                               "second_status": None if second is None else second.status,
                               "second_bound": None if second is None else getattr(second, "mip_dual_bound", None),
                               "second_weight_milp": None if runner_up is None else int(np.count_nonzero(runner_up)),
                               "second_witness": None if runner_up is None else "".join(map(str, runner_up)),
                               "exact_both": exact,
                               "weight_gap_milp": int(second.fun - first.fun) if exact else None,
                               "gap_milp": float((second.fun-first.fun)*math.log((1-float(row["physical_p"])) / (float(row["physical_p"]) if row["channel"] == "x_bsc" else float(row["physical_p"])/3))) if exact else None})
                output.append(record)
                print(record["code"], record["channel"], row["sample"], first.status, record["second_status"], flush=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("w", newline="") as handle:
        if output:
            writer = csv.DictWriter(handle, fieldnames=output[0].keys(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(output)


if __name__ == "__main__":
    main()
