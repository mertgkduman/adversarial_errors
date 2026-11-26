"""Estimate affine posterior mass with exact low-weight control strata."""
from __future__ import annotations

from dataclasses import dataclass
from fractions import Fraction
import math
from time import perf_counter

import numpy as np

from adversarial_errors.affine_posterior import AffineSpace, exact_counts, iid_mass, low_weight_support, packed


def log_weight_moments(log_weights):
    """Return log(sum weights), log(sum squared weights), and the largest log."""
    if not len(log_weights):
        return -np.inf,-np.inf,-np.inf
    peak = float(np.max(log_weights))
    relative = np.exp(log_weights-peak)
    return peak+math.log(float(relative.sum())),2*peak+math.log(float(relative@relative)),peak


def masks(code, case):
    values = np.zeros(code.n,dtype=np.uint8)
    tested = np.zeros(code.n,dtype=np.uint8)
    for q,b in case["pins"]:
        values[q] = b
        tested[q] = 1
    return packed(tested),packed(values),packed(code.logical_z),(code.logical_z@case["chosen"]) & 1


def groups_for(errors, definitions):
    tested,values,logical,labels = definitions
    in_event = np.all((errors & tested) == values,axis=1)
    in_class = np.ones(len(errors),dtype=bool)
    for check,target in zip(logical,labels,strict=True):
        indices = np.flatnonzero(in_class)
        if not len(indices):
            break
        parity = np.bitwise_count(errors[indices] & check).sum(axis=1) & 1
        in_class[indices] = parity == target
    return (in_class.astype(np.int8)*2)+in_event


@dataclass(frozen=True)
class Proposal:
    center: np.ndarray
    basis: np.ndarray
    free_mask: np.ndarray
    free_count: int
    flip_rate: float
    domain: int = 0

    def log_density(self, errors):
        distance = np.bitwise_count((errors ^ self.center) & self.free_mask).sum(axis=1)
        log_base = math.log1p(-self.flip_rate)
        return self.free_count*log_base+distance*(math.log(self.flip_rate)-log_base)


def proposal_bank(code, case, support, rng, mixed=True, refine=False):
    ordered = sorted(support,key=lambda row:int(row.sum()))
    centers = [case["chosen"]]
    for row in ordered+list(case["centers"]):
        if len(centers) == (5 if mixed else 1):
            break
        if all(not np.array_equal(old,row) for old in centers):
            centers.append(row)
    bank = []
    charts = [(center,code.hz,case["target"],0) for center in centers]
    if refine and mixed:
        chosen = case["chosen"]
        label = (code.logical_z@chosen)&1
        pin_rows = np.zeros((len(case["pins"]),code.n),dtype=np.uint8)
        pin_vals = np.asarray([v for _,v in case["pins"]],dtype=np.uint8)
        pin_rows[np.arange(len(pin_rows)),[i for i,_ in case["pins"]]] = 1
        class_a = np.vstack((code.hz,code.logical_z))
        class_s = np.concatenate((case["target"],label))
        charts.extend(((chosen,class_a,class_s,2),
                       (chosen,np.vstack((class_a,pin_rows)),np.concatenate((class_s,pin_vals)),3)))
    for center,check,target,domain in charts:
        # Give low-cost observed positions an earlier chance to be pivots.
        # Randomize the order of the remaining positions for each chart.
        order = rng.permutation(code.n)
        order = order[np.argsort(1-center[order],kind="stable")] if mixed else order
        space = AffineSpace.reduce(check,target,order)
        if space is None:
            raise ValueError("selected syndrome has no physical support")
        free,_,basis = space.basis()
        marker = np.zeros(code.n,dtype=np.uint8)
        marker[free] = 1
        flip_rates = (.018,.065,.16) if mixed else (.06,)
        if refine and mixed:
            cold = min(.012,1.8/max(len(free),1))
            flip_rates = (cold,.035,.12) if domain == 0 else (cold,.025,.10)
        for flip in flip_rates:
            bank.append(Proposal(packed(center),packed(basis),packed(marker),len(free),flip,domain))
    return bank


def local_stabilizer_shell(code, anchors, cutoff):
    """Verified single-generator and connected double-generator displacements."""
    hx = np.unique(code.hx,axis=0)
    neighborhood = [np.flatnonzero(hx[:,i]) for i in range(code.n)]
    edges = set()
    for ids in neighborhood:
        for j,a in enumerate(ids):
            edges.update((int(a),int(b)) for b in ids[j+1:])
    pairs = np.asarray(sorted(edges),dtype=int).reshape(-1,2)
    gens = packed(hx)
    both = gens[pairs[:,0]]^gens[pairs[:,1]]
    moves = np.unique(np.vstack((gens,both)),axis=0)
    output = []
    for anchor in packed(anchors):
        candidate = moves^anchor
        weights = np.bitwise_count(candidate).sum(axis=1)
        output.append(candidate[(cutoff < weights) & (weights <= cutoff+8)])
    return np.vstack(output)


def row_keys(array):
    return np.ascontiguousarray(array).view(np.dtype((np.void,array.shape[1]*array.dtype.itemsize))).ravel()


def known_support(code, case, cutoff, definitions, refine):
    low = low_weight_support(code.hz,case["target"],cutoff)
    extras = packed(case["centers"][case["centers"].sum(axis=1) > cutoff])
    if refine:
        ordered = sorted(low,key=lambda row:int(row.sum()))[:24]
        anchors = np.unique(np.vstack((case["centers"],ordered)),axis=0) if ordered else case["centers"]
        extras = np.vstack((extras,local_stabilizer_shell(code,anchors,cutoff)))
    extras = np.unique(extras,axis=0)
    together = np.vstack((packed(low),extras))
    categories = groups_for(together,definitions)
    hist = [tuple(map(int,np.bincount(
        np.bitwise_count(together[categories == i]).sum(axis=1).astype(int),minlength=code.n+1))) for i in range(4)]
    return low,extras,hist


def importance_replicate(kernel, code, case, bank, definitions, extras, cutoff, rates, rng, draws):
    reference_weight = int(case["chosen"].sum())
    counts = np.bincount(rng.integers(len(bank),size=draws),minlength=len(bank))
    sums = np.full((len(rates),4),-np.inf)
    squares = np.full_like(sums,-np.inf)
    maxima = np.full_like(sums,-np.inf)
    included = np.zeros(4,dtype=np.int64)
    integrated_keys = np.sort(row_keys(extras))
    for index,proposal in enumerate(bank):
        for start in range(0,int(counts[index]),4096):
            size = min(4096,int(counts[index])-start)
            flips = rng.random((size,proposal.free_count)) < proposal.flip_rate
            errors = kernel.expand(proposal.center,proposal.basis,flips)
            weights = np.bitwise_count(errors).sum(axis=1)
            novel = weights > cutoff
            if len(integrated_keys):
                keys = row_keys(errors)
                positions = np.searchsorted(integrated_keys,keys)
                novel &= integrated_keys[np.minimum(positions,len(integrated_keys)-1)] != keys
            if not novel.any():
                continue
            errors,weights = errors[novel],weights[novel].astype(int)
            category = groups_for(errors,definitions)
            logq = np.full(len(errors),-np.inf)
            for component in bank:
                admissible = (category & component.domain) == component.domain
                if admissible.all():
                    np.logaddexp(logq,component.log_density(errors),out=logq)
                elif admissible.any():
                    logq[admissible] = np.logaddexp(logq[admissible],component.log_density(errors[admissible]))
            logq -= math.log(len(bank))
            included += np.bincount(category,minlength=4)
            for group in np.unique(category):
                mask = category == group
                delta_weights = weights[mask]-reference_weight
                for i,p in enumerate(rates):
                    log_likelihood = delta_weights*(math.log(p)-math.log1p(-p))-logq[mask]
                    total,second,peak = log_weight_moments(log_likelihood)
                    sums[i,group] = np.logaddexp(sums[i,group],total)
                    squares[i,group] = np.logaddexp(squares[i,group],second)
                    maxima[i,group] = max(maxima[i,group],peak)
    return sums,squares,maxima,included


def select_relaxation(check, target, pins, cap=18):
    n = check.shape[1]
    rows = []
    used = np.zeros(n,dtype=bool)
    used[[j for j,_ in pins]] = True
    remaining = set(range(len(check)))
    weights = np.count_nonzero(check,axis=1)
    while remaining and len(rows) < cap:
        i = min(remaining,key=lambda j:(1-int(target[j]),int(weights[j]),
                                        int(np.count_nonzero(check[j] & used)),j))
        remaining.remove(i)
        scope = used | check[i].astype(bool)
        if scope.sum() <= 240:
            rows.append(i)
            used = scope
    return check[rows],target[rows],rows


def relaxed_histogram(kernel, check, target, pins, n, cap):
    active = np.any(check,axis=0) if len(check) else np.zeros(n,dtype=bool)
    for i,_ in pins:
        active[i] = True
    positions = {int(i):j for j,i in enumerate(np.flatnonzero(active))}
    constrained,_ = exact_counts(kernel,check[:,active],target,
                                 pins=tuple((positions[i],bit) for i,bit in pins),max_bits=cap)
    free = n-len(positions)
    free_counts = [math.comb(free,i) for i in range(free+1)]
    result = [0]*(n+1)
    for w,a in enumerate(constrained):
        if a:
            for v,b in enumerate(free_counts):
                result[w+v] += a*b
    return result


def certificates(kernel, code, case, cap):
    logical_target = (code.logical_z @ case["chosen"]) & 1
    relax_s,ts,used = select_relaxation(code.hz,case["target"],case["pins"],cap=cap)
    class_check = np.vstack((code.hz,code.logical_z))
    class_target = np.concatenate((case["target"],logical_target))
    # Allow smaller logical constraints to compete with the syndrome checks.
    order = np.r_[np.arange(len(code.hz),len(class_check)),np.arange(len(code.hz))]
    relax_c,tc,used_c = select_relaxation(class_check[order],class_target[order],case["pins"],cap=cap)
    relaxed, cache = {}, {}
    for tag,check,target in (("s",relax_s,ts),("c",relax_c,tc)):
        for suffix,pins in (("",()),("e",case["pins"])):
            key = check.tobytes(),target.tobytes(),pins
            if key not in cache:
                cache[key] = relaxed_histogram(kernel,check,target,pins,code.n,cap)
            relaxed[tag+suffix] = cache[key]
    return relaxed,dict(check_budget=cap,syndrome_relaxation=used,class_relaxation=order[used_c].tolist())


def compare_ratios(joint, physical):
    a,b,c,d = (float(x) for x in joint)
    return dict(physical_before=physical/(a+b+c+d),physical_after=physical/(b+d),
                class_before=(c+d)/(a+b+c+d),class_after=d/(b+d),branch_mass=(b+d)/(a+b+c+d))


def interval_ratio(lo, hi, other_lo, other_hi):
    return (float(lo/(lo+other_hi)) if lo+other_hi else 0.,
            float(hi/(hi+other_lo)) if hi+other_lo else 1.)


def bound_ratios(relaxed, observed, p, weight, cutoff):
    zero_prefix = (0,)*(cutoff+1)
    tail = {key:iid_mass((*zero_prefix,*counts[cutoff+1:]),p) for key,counts in relaxed.items()}
    lower = [iid_mass(row,p) for row in observed]
    high = [lower[0]+tail["s"]-tail["se"],lower[1]+tail["se"],
            lower[2]+min(tail["s"]-tail["se"],tail["c"]-tail["ce"]),lower[3]+min(tail["se"],tail["ce"])]
    total = min(sum(high),sum(lower)+tail["s"])
    event = min(high[1]+high[3],lower[1]+lower[3]+tail["se"])
    logical = min(high[2]+high[3],lower[2]+lower[3]+tail["c"])
    physical = p**weight*(1-p)**(len(observed[0])-1-weight)
    before = interval_ratio(lower[2]+lower[3],logical,lower[0]+lower[1],min(high[0]+high[1],total-lower[2]-lower[3]))
    after = interval_ratio(lower[3],min(high[3],event-lower[1]),lower[1],min(high[1],event-lower[3]))
    return lower,dict(physical_before=(float(physical/total),float(physical/sum(lower))),
                      physical_after=(float(physical/event),float(physical/(lower[1]+lower[3]))),
                      class_before=before,class_after=after,
                      class_change=(after[0]-before[1],after[1]-before[0]))


def estimate_trial(kernel,code,case,rate_labels,draws,replicates,*,cutoff=None,refine=False,check_budget=18):
    start = perf_counter()
    rates = [float(Fraction(p)) for p in rate_labels]
    definitions = masks(code,case)
    if cutoff is None:
        cutoff = 5 if code.n <= 250 else 4
    low,extras,hist = known_support(code,case,cutoff,definitions,refine)
    lower_time = perf_counter()-start
    relaxed,relaxation = certificates(kernel,code,case,check_budget)
    bounds_time = perf_counter()-start-lower_time
    payload = {}
    runtimes = {}
    for variant in ("mixture","single"):
        variant_start = perf_counter()
        variant_draws = draws
        sweeps = []
        for repeat in range(replicates):
            rng = np.random.default_rng(261125+case["case"]*101+repeat)
            bank = proposal_bank(code,case,low,rng,mixed=variant=="mixture",refine=refine)
            sweeps.append(importance_replicate(kernel,code,case,bank,definitions,extras,cutoff,rates,rng,variant_draws))
        payload[variant] = (variant_draws,sweeps)
        runtimes[variant] = perf_counter()-variant_start
    result = {}
    weight = int(case["chosen"].sum())
    for index,label in enumerate(rate_labels):
        p = Fraction(label)
        low_mass,bounds = bound_ratios(relaxed,hist,p,weight,cutoff)
        physical = p**weight*(1-p)**(code.n-weight)
        known = np.asarray([float(cell/physical) for cell in low_mass])
        stats = {}
        for name,(number,reps) in payload.items():
            sums = np.asarray([rep[0][index] for rep in reps])
            total = np.logaddexp.reduce(sums,axis=0)
            squares = np.logaddexp.reduce([rep[1][index] for rep in reps],axis=0)
            peak = np.max([rep[2][index] for rep in reps],axis=0)
            residual = np.exp(sums-math.log(number))
            pooled = known+residual.mean(axis=0)
            nonempty = np.isfinite(total)
            ess,maximum_share = np.zeros(4),np.zeros(4)
            ess[nonempty] = np.exp(2*total[nonempty]-squares[nonempty])
            maximum_share[nonempty] = np.exp(peak[nonempty]-total[nonempty])
            log_residual = total-math.log(number*len(reps))
            hit = np.sum([rep[3] for rep in reps],axis=0)
            ratio = compare_ratios(pooled,1.)
            ratio["class_change"] = ratio["class_after"]-ratio["class_before"]
            rrs = [compare_ratios(known+row,1.) for row in residual]
            rrs = [{**r,"class_change":r["class_after"]-r["class_before"]} for r in rrs]
            stats[name] = dict(draws_per_replicate=number,ratios=ratio,replicate_ratios=rrs,
                               residual_ess=ess.tolist(),residual_hits=hit.tolist(),
                               residual_max_share=maximum_share.tolist(),
                               residual_log_mass_relative_to_correction=[float(x) if np.isfinite(x) else None
                                                                         for x in log_residual],
                               exact_fraction_of_estimate=np.divide(known,pooled,out=np.zeros(4),where=pooled>0).tolist())
        result[label] = dict(certified_bounds=bounds,low_weight_only=compare_ratios(known,1.),**stats)
    return dict(approximate=result,exhaustive_weight_cutoff=cutoff,low_weight_solutions=len(low),refined=refine,
                additional_verified_representatives=len(extras),relaxation=relaxation,
                timing=dict(low_weight_seconds=lower_time,bounds_seconds=bounds_time,estimator_seconds=runtimes,
                            total_seconds=perf_counter()-start))
