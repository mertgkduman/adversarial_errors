"""Replay the saved BB72 case and audit alternate Beam stopping rules."""
from __future__ import annotations

import argparse
from dataclasses import replace
from fractions import Fraction
import json
from pathlib import Path

import numpy as np

from adversarial_errors.affine_posterior import HistogramKernel, exact_counts, iid_mass, low_weight_support
from adversarial_errors.degeneracy_paths import BeamPaths
from bp_registry.canonical.fair_legs import FairLegController
from run_degeneracy_channel import ROOT, key_from_bits, load_code, logical_labels, survey_identity
from run_posterior_scale import seeded_iid_cases


def replay(survey, library, recorded, threads):
    kernel_identity = survey_identity(survey)
    code,_ = load_code("bb72",survey)
    p = Fraction(".06")
    case = next(seeded_iid_cases(code,1))
    if case["case"] != 14 or case["syndrome"] != recorded["syndrome"]:
        raise ValueError("seeded replay diverged from the archived case")
    check,target = code.hz,case["target"]
    config = BeamPaths(code,float(p)).config
    base = FairLegController(check,target,error_rate=float(p),config=config)
    ordinary = base.run_beam(base.initial_bp())
    if key_from_bits(ordinary.candidate) != recorded["correction"]:
        raise ValueError("first accepted solution diverged from the saved correction")
    expanded = FairLegController(check,target,error_rate=float(p),config=replace(config,solution_limit=8))
    root = expanded.initial_bp()
    run = expanded.run_beam(root)
    reference = ordinary.initial
    if (not np.array_equal(root.posterior,reference.posterior)
            or root.edge_messages != reference.edge_messages):
        raise ValueError("matched root state changed")

    kernel = HistogramKernel(library.resolve(),threads)
    s = iid_mass(recorded["histograms"]["syndrome"],p)
    physical_support = low_weight_support(check,target,5)
    if sum(np.count_nonzero(physical_support,axis=1) == 3) != recorded["histograms"]["syndrome"][3]:
        raise ValueError("the low-weight witness catalogue did not reproduce the exact weight-three count")
    complete_class = np.vstack((check,code.logical_z))
    class_masses = {}

    def candidate_details(candidate):
        if np.any(candidate > 1) or not np.array_equal((check@candidate)&1,target):
            raise ValueError("candidate does not satisfy the original syndrome")
        label = key_from_bits(logical_labels(code,candidate[None,:])[0])
        if label not in class_masses:
            cs = np.r_[target,(code.logical_z@candidate)&1]
            counts,_ = exact_counts(kernel,complete_class,cs)
            class_masses[label] = iid_mass(counts,p)
        weight = int(candidate.sum())
        pe = p**weight*(1-p)**(code.n-weight)
        return dict(coordinates=np.flatnonzero(candidate).tolist(),weight=weight,logical_class=label,
                    representative_given_syndrome=float(pe/s),class_given_syndrome=float(class_masses[label]/s),
                    physical_mass=str(pe),class_mass=str(class_masses[label]))

    parents = {root.stage_id:root}
    branch_rows = []
    joint = {}
    for unit in run.units:
        segment = unit.segment
        parent = parents[unit.parent_id]
        if segment is None:
            raise ValueError("unexpected work denial in this two-level audit")
        parents[segment.stage_id] = segment
        # Give each fixed subproblem more time, starting from the same saved
        # parent messages. This holds traversal, priors and branch variables fixed.
        continued = expanded._bp_segment(fixed=segment.fixed,iterations=100,stage_id=segment.stage_id,
                                         warm_messages=parent.edge_messages,
                                         start_posterior=expanded._lift_posterior(parent))
        if not continued.converged:
            raise ValueError(f"100-sweep continuation did not find a valid result on {unit.unit_id}")
        if segment.converged and not np.array_equal(continued.candidate,segment.candidate):
            raise ValueError("replay changed a previously converged correction")
        admissible = np.ones(len(physical_support),dtype=bool)
        for index,value in segment.fixed:
            admissible &= physical_support[:,index] == value
        candidates = physical_support[admissible]
        weights = candidates.sum(axis=1)
        exact_min = int(weights.min())
        minimizers = int(np.count_nonzero(weights==exact_min))
        if continued.candidate.sum() != exact_min:
            raise ValueError("continued BP ranked differently from the exact minimum on this case")
        branch_counts,_ = exact_counts(kernel,check,target,pins=segment.fixed)
        if next(w for w,count in enumerate(branch_counts) if count) != exact_min or branch_counts[exact_min] != minimizers:
            raise ValueError("independent exact minimum checks disagree")
        branch_mass = iid_mass(branch_counts,p)
        joint[unit.unit_id] = branch_mass
        candidate = candidate_details(continued.candidate)
        branch_rows.append(dict(id=unit.unit_id,parent=unit.parent_id,fixed=segment.fixed,
                                next_variable=segment.next_variable,initial_iterations=segment.iterations,
                                initial_valid=segment.converged,initial_status=unit.status,
                                initial_reliability=segment.reliability_score,
                                continued_iterations=continued.iterations,exact_min_weight=exact_min,
                                number_of_minimizers=minimizers,
                                branch_given_syndrome=float(branch_mass/s),
                                candidate=candidate,
                                representative_given_branch=float(Fraction(candidate["physical_mass"])/branch_mass)))

    for parent,total in [(root.stage_id,s),*joint.items()]:
        child_masses = [joint[row["id"]] for row in branch_rows if row["parent"] == parent]
        if child_masses and sum(child_masses) != total:
            raise ValueError("exact branch pair does not partition its parent")
    root_leaders = [candidate_details(row) for row in physical_support if row.sum() == 3]
    light_masses = [Fraction(row["class_mass"]) for row in root_leaders]
    if (len({row["logical_class"] for row in root_leaders}) != 2
            or min(light_masses) <= s-sum(light_masses)):
        raise ValueError("expected that the two weight-three classes dominate the posterior")
    return dict(kernel=kernel_identity,n=code.n,k=code.k,syndrome=case["syndrome"],physical_p=float(p),
                root=dict(selected_variable=root.next_variable,iterations=root.iterations,
                          accumulated_llr_at_split=float(root.sum_llr[root.next_variable]),
                          terminal_llr_at_split=float(root.posterior[root.next_variable])),
                first_hit=dict(selected=ordinary.selected_stage_id,stopping_reason=ordinary.stopping_reason,
                               visited=[unit.unit_id for unit in ordinary.units]),
                two_rounds=dict(selected=run.selected_stage_id,stopping_reason=run.stopping_reason),
                candidates=branch_rows,weight_three_leaders=root_leaders,
                injected=candidate_details(case["centers"][1]))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey",type=Path,required=True)
    parser.add_argument("--library",type=Path,required=True)
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--threads",type=int,default=1)
    args = parser.parse_args()
    source = ROOT/"results/posterior-scale/bb72-exact.jsonl"
    recorded = next(row for row in map(json.loads,source.read_text().splitlines()) if row.get("case") == 14)
    result = replay(args.survey,args.library,recorded,args.threads)
    args.output.write_text(json.dumps(result,indent=2,allow_nan=False)+"\n")
    print(result["syndrome"],len(result["candidates"]),len(result["weight_three_leaders"]))


if __name__ == "__main__":
    main()
