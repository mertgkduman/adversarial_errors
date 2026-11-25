"""Enumerate X-only syndromes and audit the canonical controller decisions."""
from __future__ import annotations

import argparse
import csv
from dataclasses import replace
import gzip
from hashlib import sha256
import json
import math
from pathlib import Path

import numpy as np

from adversarial_errors.degeneracy_paths import BeamPaths, PriorTiltPaths
from adversarial_errors.degeneracy_posterior_paths import _event_mask
from bp_registry.canonical.fair_legs import FairLegController
from bp_registry.canonical.numerics import MIN_SUM_CPU_F64, finite_saturate
from bp_registry.canonical.prior_tilt import PriorTiltDecoder, PriorTiltSpec
from bp_registry.canonical.schedules import EdgeTable
from bp_registry.quaternary.compiled import CompiledBp4Graph
from exact_degeneracy_syndromes import complete_alphabet
from run_degeneracy_channel import PAULI_ORDER, key_from_bits, load_code, logical_labels, survey_identity, syndromes
from trace_exact_degeneracy import CompiledAscedPaths, convert

RELAY_SEEDS = tuple(f"mechanism-pilot-{i}" for i in range(4))


def normalize(log_scores):
    relative = np.exp(log_scores-log_scores.max())
    return relative/relative.sum()


class ExactSyndrome:
    """Physical probability and class membership over the complete fiber."""

    def __init__(self, code, target, support, p):
        self.code = code
        self.target = target
        self.support = support
        labels = tuple(key_from_bits(x) for x in logical_labels(code, support))
        self.classes, self.class_indices = np.unique(labels, return_inverse=True)
        self.class_indices = self.class_indices.ravel()
        self.class_count = len(self.classes)
        weights = np.count_nonzero(support,axis=1)
        self.prior_llr = math.log((1-p)/p)
        self.log_weights = -weights*self.prior_llr
        self.physical_log_norm = float(np.logaddexp.reduce(self.log_weights))
        self.probability = math.exp(self.physical_log_norm + code.n*math.log1p(-p))
        self.physical = np.exp(self.log_weights-self.physical_log_norm)
        self.class_masses = self.masses(self.physical)
        self.map_mass = float(self.class_masses.max())
        self.map_classes = np.isclose(self.class_masses, self.map_mass, atol=1e-13, rtol=0)
        leaders = []
        ties = []
        for group in range(self.class_count):
            members = np.flatnonzero(self.class_indices == group)
            top = members[weights[members] == weights[members].min()]
            leaders.append(top)
            ties.append(len(top) > 1)
        self.leaders = leaders
        self.ties = np.asarray(ties)
        self.focus_class = int(np.argmax(self.class_masses))
        leading = leaders[self.focus_class]
        self.focus_pair = leading[:2] if len(leading) >= 2 else None
        self.tie_mass = float(self.class_masses[self.ties].sum())

    def masses(self, probability):
        return np.bincount(self.class_indices, weights=probability, minlength=self.class_count)

    def candidate(self, candidate):
        if candidate is None or not np.array_equal(syndromes(self.code, candidate[None,:])[0], self.target):
            return None
        label = key_from_bits(logical_labels(self.code, candidate[None,:])[0])
        found = np.flatnonzero(self.classes == label)
        mass = float(self.class_masses[found[0]]) if len(found) else 0.
        return {"class": label, "physical_class_mass": mass,
                "map_class": bool(len(found) and self.map_classes[found[0]])}

    def event(self, candidate, *, mask=None, offset=None, posterior=None):
        active = np.ones(len(self.support), dtype=bool) if mask is None else mask
        physical_mass = float(self.physical[active].sum())
        result = {"candidate": self.candidate(candidate), "original_mass_retained": physical_mass}
        if posterior is not None:
            odds = -(self.support @ posterior)
            result["bp_factorized_map_class_mass"] = float(
                self.masses(normalize(odds))[self.map_classes].sum())
            if self.focus_pair is not None:
                result["bp_factorized_first_in_tied_pair"] = float(normalize(odds[self.focus_pair])[0])
        if not active.any():
            return {**result, "map_class_mass": None, "leading_original_rep_survival": None,
                    "separated_tied_class_mass": None}
        scores = self.log_weights if offset is None else self.log_weights-self.support @ offset
        normalized = np.zeros(len(self.support))
        normalized[active] = normalize(scores[active])
        pair = self.focus_pair
        if pair is not None:
            members = active[pair]
            if members.any():
                result["first_in_original_tied_pair"] = float(normalize(scores[pair])[0] if members.all() else members[0])
        separated = 0.
        for group, leaders in enumerate(self.leaders):
            remaining = leaders[active[leaders]]
            if self.ties[group] and len(remaining) and (
                    len(remaining) < len(leaders) or np.ptp(scores[remaining]) > 1e-9):
                separated += self.class_masses[group]
        map_leaders = np.concatenate([self.leaders[i] for i in np.flatnonzero(self.map_classes)])
        return {**result, "map_class_mass": float(self.masses(normalized)[self.map_classes].sum()),
                "leading_original_rep_survival": float(active[map_leaders].mean()),
                "separated_tied_class_mass": float(separated)}

    def run(self, candidate, events, updates, base, extra=None):
        selected = self.candidate(candidate)
        discovered = [value for value in (base, selected, *(event["candidate"] for event in events)) if value]
        best = max((s["physical_class_mass"] for s in discovered), default=0.)
        actual = selected["physical_class_mass"] if selected else 0.
        if actual > best+1e-12 or best > self.map_mass+1e-12:
            raise ValueError("candidate discovery and selection masses are inconsistent")
        return dict(selected=selected, exact_success=actual, best_discovered=best,
                    discovery_deficit=max(0.,self.map_mass-best), selection_regret=max(0.,best-actual),
                    events=events, c2v_updates=int(updates), **(extra or {}))


def exact_fibers(code):
    alphabet = complete_alphabet(code,"x_bsc",300_000)
    if alphabet is None:
        raise ValueError("binary error space exceeds the pilot's complete-enumeration limit")
    values, indices = np.unique(syndromes(code,alphabet), axis=0, return_inverse=True)
    indices = indices.ravel()
    order = np.argsort(indices,kind="stable")
    boundaries = np.cumsum(np.bincount(indices))[:-1]
    return tuple(zip(values,np.split(alphabet[order],boundaries),strict=True))


def config_update_count(work):
    return work.check_to_variable_updates


def fair_run(controller, root, oracle, method, seed=None, *, retain_incumbent=False):
    if method == "beam":
        run = controller.run_beam(root)
    else:
        run = controller.run_relay(root, sample_seed_identity=seed)
    events = []
    previous = root
    for unit in run.units:
        segment = unit.segment
        if segment is None:
            continue
        metadata = dict(id=unit.unit_id, parent=unit.parent_id, status=unit.status,
                        iterations=segment.iterations, fixed=segment.fixed)
        if method == "beam":
            mask = _event_mask(oracle.support,"beam","x",{"fixed":segment.fixed})
            update = oracle.event(segment.candidate,mask=mask)
            metadata["ranking_score"] = segment.reliability_score
        else:
            config = controller.config
            material = sha256(f"{config.relay_seed}:{seed}:leg:{unit.index}".encode()).digest()
            rng = np.random.Generator(np.random.PCG64(int.from_bytes(material[:16],"big")))
            gamma = rng.uniform(config.relay_gamma_low,config.relay_gamma_high,oracle.code.n)
            if sha256(np.asarray(gamma,dtype="<f8").tobytes()).hexdigest() != unit.gamma_sha256:
                raise ValueError("failed to reproduce canonical Relay memory strengths")
            prior = controller.channel_priors
            entry = finite_saturate((1-gamma)*prior+gamma*previous.posterior,
                                    boundary="mechanism_pilot_relay_entry",profile=MIN_SUM_CPU_F64)
            update = oracle.event(segment.candidate,offset=entry-prior,posterior=segment.posterior)
            metadata.update(effective_model="first-sweep affine prior",gamma_sha256=unit.gamma_sha256,
                            gamma_min=unit.gamma_min,gamma_max=unit.gamma_max)
        previous = segment
        events.append({**metadata,**update})
    candidate = run.candidate
    origin = run.selected_stage_id
    if retain_incumbent and (candidate is None or root.candidate.sum() <= candidate.sum()):
        candidate,origin = root.candidate,root.stage_id
    return oracle.run(candidate,events,config_update_count(run.total_work),
                      oracle.candidate(root.candidate),dict(selected_origin=origin))


def relay_constant(controller, root, oracle, gamma_value):
    previous = root
    config = controller.config
    edges = int(np.count_nonzero(controller.h))
    updates = config_update_count(root.work)
    events = []
    gamma = np.full(oracle.code.n,gamma_value)
    for i in range(config.max_extra_units):
        if previous.converged:
            break
        remaining = config.max_extra_c2v_updates-(updates-config_update_count(root.work))
        count = min(config.extra_iterations_per_unit,remaining//edges)
        if count <= 0:
            break
        segment = controller._bp_segment(fixed=(),iterations=count,stage_id=f"constant-leg-{i+1}",
                                         start_posterior=previous.posterior,relay_gamma=gamma)
        updates += config_update_count(segment.work)
        offset = gamma*(previous.posterior-controller.channel_priors)
        events.append(dict(id=segment.stage_id,iterations=segment.iterations,gamma=gamma_value,
                           **oracle.event(segment.candidate,offset=offset,posterior=segment.posterior)))
        previous = segment
    return oracle.run(previous.candidate if previous.converged else None,events,updates,oracle.candidate(root.candidate))


def controllers_at_rate(code, fibers, p, output, continue_after_match=False):
    beam_config = BeamPaths(code,p).config
    tilt_spec = PriorTiltSpec(initial=10,round_len=5,rounds=4)
    tilt = PriorTiltPaths(code,p,spec=tilt_spec,seed=261125)
    no_tilt = PriorTiltDecoder(EdgeTable.from_check_matrix(code.hz),tilt.decoder.prior,
                               PriorTiltSpec(initial=10,round_len=5,rounds=4,phases=((.1,0.,0.,2.),)),261125)
    priors = np.tile([1-p-2e-12,p,1e-12,1e-12],(code.n,1))
    asced = CompiledAscedPaths(code,p,priors=priors)
    plain = CompiledBp4Graph.from_working_checks(PAULI_ORDER[code.pauli_checks],priors)
    plain_edges = int(np.count_nonzero(code.pauli_checks))
    extended_edges = int(np.count_nonzero(asced.batch.h_ext))
    asced_work_cap = (4*asced.iterations*extended_edges)//plain_edges
    rows = []
    fits_mass = 0.
    for shot, (target,support) in enumerate(fibers):
        oracle = ExactSyndrome(code,target,support,p)
        fits_mass += oracle.probability
        sector = target[len(code.hx):]
        fair = FairLegController(code.hz,sector,error_rate=p,config=beam_config)
        root = fair.initial_bp()
        root_eval = oracle.candidate(root.candidate)
        runs = dict(root=oracle.run(root.candidate,[],config_update_count(root.work),None))
        continuation = fair._bp_segment(fixed=(),iterations=50,stage_id="continuous")
        runs["continuous_50"] = oracle.run(continuation.candidate,[],config_update_count(continuation.work),root_eval)
        runs["beam"] = fair_run(fair,root,oracle,"beam")
        for index, seed in enumerate(RELAY_SEEDS):
            runs[f"relay_{index}"] = fair_run(fair,root,oracle,"relay",f"{seed}:{shot}")
        if continue_after_match:
            if root.converged:
                extended = FairLegController(code.hz,sector,error_rate=p,config=beam_config)
                incumbent = extended.adopt_verified_initial(replace(root,converged=False))
                runs["beam_after_match"] = fair_run(extended,incumbent,oracle,"beam",retain_incumbent=True)
                for index, seed in enumerate(RELAY_SEEDS):
                    runs[f"relay_after_match_{index}"] = fair_run(
                        extended,incumbent,oracle,"relay",f"{seed}:{shot}",retain_incumbent=True)
            else:
                runs["beam_after_match"] = runs["beam"]
                for index in range(len(RELAY_SEEDS)):
                    runs[f"relay_after_match_{index}"] = runs[f"relay_{index}"]
        for name, gamma in (("relay_fixed",.1),("relay_reset",0.)):
            runs[name] = relay_constant(fair,root,oracle,gamma)
        tilted = tilt.run(sector,shot_id=shot)
        events = [dict(id=event["stage"],active_offsets=int(np.count_nonzero(event["offsets"])),
                       **oracle.event(event["candidate"],offset=event["offsets"])) for event in tilted["events"]]
        runs["priortilt"] = oracle.run(tilted["correction"],events,tilted["directed_edge_updates"]//2,None)
        zero = no_tilt.decode(sector,shot=shot)
        runs["priortilt_no_offset"] = oracle.run(zero.candidate,[],zero.directed_edge_updates//2,None)
        affiliated = asced.run(target,shot_id=shot)
        events = [dict(id=event["path_id"],extended_valid=event["extended_valid"],
                       constraints=event["constraints"],iterations=event["iterations"],
                       **oracle.event(event["candidate"],mask=_event_mask(
                           support,"asced","pauli",event))) for event in affiliated["events"]]
        if not math.isclose(sum(event["original_mass_retained"] for event in events),1.,abs_tol=1e-11):
            raise ValueError("aSCED virtual paths do not partition the physical syndrome support")
        runs["asced"] = oracle.run(affiliated["correction"],events,
                                   extended_edges*sum(event["iterations"] for event in events),None,
                                   dict(selected_origin=affiliated["selected_origin"]))
        for name, cap in (("qbp_20",20),("qbp_matched_ceiling",asced_work_cap)):
            current = plain.run(target,max_iterations=cap)
            runs[name] = oracle.run(PAULI_ORDER[current.candidate],[],int(current.iterations)*plain_edges,None)
        row = dict(syndrome=key_from_bits(target),p=p,physical_mass=oracle.probability,
                   map_success=oracle.map_mass, map_class_count=int(oracle.map_classes.sum()),
                   tied_class_mass=oracle.tie_mass,root_failed=root_eval is None,runs=runs,
                   focus_class=oracle.classes[oracle.focus_class],
                   original_tied_pair=(None if oracle.focus_pair is None else
                                       [key_from_bits(support[i]) for i in oracle.focus_pair]))
        rows.append(row)
        output.write(json.dumps(row,default=convert,allow_nan=False,separators=(",",":"))+"\n")
    if not math.isclose(fits_mass,1.,abs_tol=1e-11):
        raise ValueError("physical syndrome masses do not normalize")
    return rows,asced_work_cap


def aggregate(code,p,rows):
    controls = {"beam":"continuous_50","priortilt":"priortilt_no_offset","asced":"qbp_matched_ceiling"}
    for method in rows[0]["runs"]:
        reference = controls.get(method,"continuous_50" if method.startswith("relay") else "root")
        if "_after_match" in method:
            reference = method.replace("_after_match","")
        metrics = {k:0. for k in ("failure","syndrome_failure","discovery_deficit","selection_regret",
                                    "better_than_control","worse_than_control","rescued_class_mass",
                                    "regressed_class_mass","mean_c2v","eventful_syndrome_mass",
                                    "seen_exact_tie_separation_mass","zero_support_valid_candidate_mass")}
        for row in rows:
            weight = row["physical_mass"]
            entry,control = row["runs"][method],row["runs"][reference]
            metrics["failure"] += weight*(1-entry["exact_success"])
            metrics["syndrome_failure"] += weight*(entry["selected"] is None)
            for key in ("discovery_deficit","selection_regret"):
                metrics[key] += weight*entry[key]
            delta = entry["exact_success"]-control["exact_success"]
            metrics["better_than_control"] += weight*(delta > 1e-12)
            metrics["worse_than_control"] += weight*(delta < -1e-12)
            selected = entry["selected"]
            control_selected = control["selected"]
            if (None if selected is None else selected["class"]) != (
                    None if control_selected is None else control_selected["class"]):
                metrics["rescued_class_mass"] += weight*entry["exact_success"]
                metrics["regressed_class_mass"] += weight*control["exact_success"]
            metrics["mean_c2v"] += weight*entry["c2v_updates"]
            metrics["eventful_syndrome_mass"] += weight*bool(entry["events"])
            metrics["seen_exact_tie_separation_mass"] += weight*max(((event["separated_tied_class_mass"] or 0.)
                                                                     for event in entry["events"]),default=0.)
            metrics["zero_support_valid_candidate_mass"] += weight*any(
                event["candidate"] is not None and event["original_mass_retained"] == 0. for event in entry["events"])
        yield dict(code=code,physical_p=p,syndromes=len(rows),decoder=method,control=reference,
                   bayes_failure=sum(row["physical_mass"]*(1-row["map_success"]) for row in rows),**metrics)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey",type=Path,required=True)
    parser.add_argument("--code",choices=("color","surface"),required=True)
    parser.add_argument("--rates",type=float,nargs="+",default=[.02,.06,.10])
    parser.add_argument("--output",type=Path,required=True)
    parser.add_argument("--continue-after-match",action="store_true",
                        help="add Beam and Relay ablations with a physical-weight incumbent")
    args = parser.parse_args()
    if len(set(args.rates)) != len(args.rates) or not all(0 < p < .5 for p in args.rates):
        parser.error("rates must be unique with 0 < p < .5")
    identity = survey_identity(args.survey)
    code,source = load_code(args.code,args.survey)
    args.output.mkdir(parents=True,exist_ok=True)
    fibers = exact_fibers(code)
    summary = []
    manifests = []
    for p in args.rates:
        path = args.output/f"{p:.8g}-syndromes.jsonl.gz"
        with gzip.open(path,"wt",encoding="utf-8") as output:
            rows,cap = controllers_at_rate(code,fibers,p,output,args.continue_after_match)
        summary.extend(aggregate(args.code,p,rows))
        manifests.append(dict(p=p,path=path.name,sha256=sha256(path.read_bytes()).hexdigest(),asced_matched_qbp_cap=cap))
        print(args.code,p,len(rows),flush=True)
    with (args.output/"summary.csv").open("w",newline="") as output:
        writer = csv.DictWriter(output,fieldnames=list(summary[0]),lineterminator="\n")
        writer.writeheader()
        writer.writerows(summary)
    receipt = dict(kernel=identity,code=args.code,source=source,checks=code.matrix_hash,channel="x_bsc",
                   physical_patterns=2**code.n,syndromes=len(fibers),rates=manifests,relay_seeds=RELAY_SEEDS,
                   continue_after_match=args.continue_after_match)
    (args.output/"manifest.json").write_text(json.dumps(receipt,indent=2)+"\n")


if __name__ == "__main__":
    main()
