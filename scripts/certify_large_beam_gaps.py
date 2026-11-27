"""Bound exact leading-class gaps for paired 4D toric and HGP225 continuations."""
from __future__ import annotations

import argparse
from concurrent.futures import ProcessPoolExecutor
import json
from math import ceil, log
from pathlib import Path
import warnings

import numpy as np
from scipy.optimize import Bounds, LinearConstraint, milp
from scipy.sparse import csr_matrix, eye, hstack, vstack

from run_bb72_continuation_posteriors import COLLECTION, completed_prefix
from run_degeneracy_channel import ROOT, key_from_bits
from study_beam_convergence import RecordedBeam, config_for, load_study_code, measure
from summarize_beam_convergence import chosen, read_rows, unpack

POLICIES = {"4d-toric": "sibling-4", "hgp225": "frontier-16-deep"}


def select_cases(collection, controls):
    for code, policy in POLICIES.items():
        path = collection/"convergence/shards"/f"{code}-0.04-iid.rows.jsonl.gz"
        rows = list(read_rows(path))
        changed = []
        for r in rows:
            _, result = chosen(policy,r)
            if result is not None and result[0] < r["weight"] and result[2] != r["correct"]:
                changed.append((r,"rescue" if result[2] else "regression"))
        reserved = {r["syndrome"] for r,_ in changed}
        for r, reason in changed:
            yield code, reason, r["case"], r
            pool = []
            for option in rows:
                work, result = chosen(policy,option)
                if (option["depth"] != r["depth"] or option["syndrome"] in reserved
                        or work == 0 or (result is not None and result[0] < option["weight"]
                                         and result[2] != option["correct"])):
                    continue
                metric = (option["correct"] != r["correct"], abs(option["weight"]-r["weight"]),
                          option["case"])
                pool.append((metric,option))
            picked = 0
            for _, option in sorted(pool,key=lambda x:x[0]):
                if picked == controls:
                    break
                if option["syndrome"] in reserved:
                    continue
                reserved.add(option["syndrome"])
                yield code, "matched_no_change", r["case"], option
                picked += 1


class BinaryClassBounds:
    """Solve two parity-constrained integer programs with feasible witness bounds."""
    def __init__(self, code, timeout):
        self.n = code.n
        self.h = np.vstack((code.hz,code.logical_z))
        m = len(self.h)
        parity_columns = -2 * eye(m,format="csr")
        system = hstack((csr_matrix(self.h),parity_columns),format="csr")
        self.objective = np.r_[np.ones(self.n),np.zeros(m)]
        self.integrality = np.ones(m+self.n,dtype=np.uint8)
        self.system = vstack((system,csr_matrix(self.objective[None,:])),format="csr")
        self.variable_bounds = Bounds(np.zeros(m+self.n),np.r_[np.ones(self.n),self.h.sum(axis=1)//2])
        self.options = dict(time_limit=timeout,mip_rel_gap=0.,threads=1)
        self.stabilizers = code.hx
        self.fixed_weight_parity = bool(np.all(self.stabilizers.sum(axis=1)%2==0))

    def solve(self, target, upper, exclude=None):
        a = self.system
        lower = np.r_[target,-np.inf]
        upper_limit = np.r_[target,upper]
        if exclude is not None:
            difference = np.r_[1-2*exclude.astype(np.int8),np.zeros(len(target))]
            a = vstack((a,csr_matrix(difference[None,:])),format="csr")
            lower = np.r_[lower,1-int(exclude.sum())]
            upper_limit = np.r_[upper_limit,np.inf]
        with warnings.catch_warnings():
            warnings.filterwarnings("ignore",message="Unrecognized options detected:.*threads")
            result = milp(self.objective,integrality=self.integrality,bounds=self.variable_bounds,
                          constraints=LinearConstraint(a,lower,upper_limit),options=self.options)
        e = None
        if result.x is not None:
            e = np.rint(result.x[:self.n]).astype(np.uint8)
            if (np.any(e>1) or not np.array_equal((self.h@e)&1,target)
                    or (exclude is not None and np.array_equal(e,exclude))
                    or abs(int(e.sum())-result.fun)>1e-5):
                raise AssertionError("integer program returned an invalid class witness")
        bound = getattr(result,"mip_dual_bound",None)
        if result.status not in (0,1):
            raise AssertionError(f"feasible-witness constrained solve returned {result.status}")
        return result.status, e, max(ceil(bound-1e-6),0) if bound is not None and np.isfinite(bound) else 0

    def bound(self, seed):
        target = (self.h@seed)&1
        local = np.unique(np.vstack((seed,self.stabilizers^seed)),axis=0)
        valid = sorted(local,key=lambda e:int(e.sum()))
        first_status, first, lower1 = self.solve(target,int(valid[0].sum()))
        if first is None:
            first = valid[0]
        upper = next(int(e.sum()) for e in valid if np.any(e!=first))
        second_status, second, lower2 = self.solve(target,upper,first)
        known = {key_from_bits(e):e for e in (*valid,first,second) if e is not None}
        if any(not np.array_equal((self.h@e)&1,target) for e in known.values()):
            raise AssertionError("a seeded neighbor left the class")
        pair = sorted(known.values(), key=lambda e:int(e.sum()))[:2]
        w1,w2 = (int(e.sum()) for e in pair)
        lower2=max(lower1,lower2)
        if self.fixed_weight_parity:
            parity=int(seed.sum())%2
            lower1+=(parity-lower1)%2
            lower2+=(parity-lower2)%2
        if not (lower1<=w1 and lower2<=w2):
            raise AssertionError("weight bounds contradict feasible class representatives")
        gap=[max(0,lower2-w1),w2-lower1]
        return dict(minimum=[lower1,w1],second=[lower2,w2],gap=gap,
                    best=key_from_bits(pair[0]),runner_up=key_from_bits(pair[1]),
                    statuses=[first_status,second_status])


def init(args):
    global cli, code_cache
    cli,code_cache=args,{}


def solve_case(item):
    name, reason, matched, sample=item
    if name not in code_cache:
        code,_=load_study_code(name,cli.survey)
        controller=RecordedBeam(code.hz,.04,config_for(code.hz))
        kernel=BinaryClassBounds(code,cli.time_limit)
        code_cache[name]=(code,controller,kernel)
    code,controller,kernel=code_cache[name]
    syndrome=unpack(sample["syndrome"],len(code.hz))
    error=unpack(sample["error"],code.n)
    controller.reset(syndrome)
    first, work, records, _, _=measure(controller)
    mode=POLICIES[name]
    proposal=records[mode.removesuffix("-deep")].proposal
    extra, previous=chosen(mode,sample)
    if first is None or int(first.candidate.sum())!=sample["weight"] or work!=sample["prefix"]:
        raise AssertionError("initial correction diverged")
    selected=proposal if previous is not None and previous[0]<sample["weight"] else first
    classes={}
    roles={}
    for label, vector in (("incumbent",first.candidate),("returned",selected.candidate),("injected",error)):
        if not np.array_equal((code.hz@vector)&1,syndrome):
            raise AssertionError("replayed candidate has the wrong syndrome")
        key=key_from_bits((code.logical_z@vector)&1)
        roles[label]=key
        if key not in classes:
            bounds=kernel.bound(vector)
            bounds["log_odds_interval"]=[g*log(.96/.04) for g in bounds["gap"]]
            classes[key]=bounds
    first_ok=roles["incumbent"]==roles["injected"]
    last_ok=roles["returned"]==roles["injected"]
    outcome = ("rescue" if last_ok else "regression") if first_ok!=last_ok else "matched_no_change"
    if first_ok!=sample["correct"] or outcome!=reason:
        raise AssertionError("replayed logical outputs differ")
    return dict(code=name,p=.04,policy=mode,depth=sample["depth"],case=sample["case"],selection=reason,
                match=matched,syndrome=sample["syndrome"],roles=roles,classes=classes,
                first_weight=sample["weight"],returned_weight=int(selected.candidate.sum()),
                extra_updates=extra,time_limit=cli.time_limit)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--collection",type=Path,default=COLLECTION)
    p.add_argument("--survey",type=Path,default=ROOT/".git/degeneracy-runtime/survey")
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--time-limit",type=float,default=.75)
    p.add_argument("--controls",type=int,default=1)
    p.add_argument("--workers",type=int,default=2)
    a=p.parse_args()
    cases=list(select_cases(a.collection,a.controls))
    a.output.parent.mkdir(parents=True, exist_ok=True)
    temp=a.output.with_suffix(".jsonl.tmp")
    keys=[(code,reason,match,sample["case"]) for code,reason,match,sample in cases]
    completed=completed_prefix(temp,a.output,keys,("code","selection","match","case"))
    if a.output.exists():
        return
    with ProcessPoolExecutor(max_workers=a.workers,initializer=init,initargs=(a,)) as pool,temp.open("a") as stream:
        for row in pool.map(solve_case,cases[completed:]):
            print(json.dumps(row,separators=(",",":"),allow_nan=False),file=stream,flush=True)
            print(row["code"],row["selection"],row["case"],flush=True)
    temp.replace(a.output)


if __name__=="__main__":
    main()
