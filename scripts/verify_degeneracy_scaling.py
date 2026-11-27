"""Evaluate proved toric finite-size bounds and cross-check joint MAP/tie masses."""
import csv
import math
from fractions import Fraction
from pathlib import Path

import numpy as np

from size_channel import leading

OUT = Path("results/degeneracy-size")


def write_table(name, rows):
    with (OUT/name).open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def toric_window(d, c):
    # Valid for d>=9, where every length-six simple cycle bounds a domino.
    assert d >= 9
    p = c/d
    mean = 6*c*c
    target = -math.expm1(-mean)
    poisson_error = min(1, 1/mean)*6*d*d*(11*p**4 + 10*p**3)
    heavy_star = d*d*p**3*(4-3*p)
    heavy_domino = 2*d*d*sum(math.comb(6,i)*p**i*(1-p)**(6-i) for i in range(3,7))
    z = 6*math.sqrt(p*(1-p))
    longer = 4*d*d*z**8/(3*(1-z)) if z < 1 else 1
    error = poisson_error + heavy_star + heavy_domino + longer
    # Log-space retains meaningful logical bounds even at very large distances.
    logical_log10 = min(0., math.log10(4*d*d/(3*(1-z))) + d*math.log10(z)) if z < 1 else 0.
    return dict(distance=d, c=c, p=p, poisson_mean=mean, tie_limit=target,
                certified_tie_lower=max(0.,target-error), certified_tie_upper=min(1.,target+error),
                log10_logical_error_upper=logical_log10)


def exact_joint(d, rate, spectra, tied):
    # Rational rate gives exact integer comparisons for logical MAP ties.
    n = 2*d*d
    a, den = rate.numerator, rate.denominator
    weights = np.array([a**w*(den-a)**(n-w) for w in range(n+1)], dtype=object)
    class_mass = (spectra @ weights).reshape(-1,4)
    total = den**n
    assert class_mass.sum()==total
    winners = class_mass == class_mass.max(axis=1, keepdims=True)
    # Scale by lcm(1,2,3,4) to count uniform random logical MAP tie breaks.
    failed = class_mass*(12-winners*(12//winners.sum(axis=1, keepdims=True)))
    f = Fraction(int(class_mass[tied].sum()),total)
    logical = Fraction(int(failed.sum()),12*total)
    joint = Fraction(int(failed[tied].sum()),12*total)
    b = sum(math.comb(d,i)*rate**i*(1-rate)**(d-i) for i in range(d//2+1,d+1))
    if d%2==0:
        b += Fraction(1,2)*math.comb(d,d//2)*(rate*(1-rate))**(d//2)
    assert logical >= b >= rate**d
    assert max(0,f+logical-1) <= joint <= min(f,logical)
    return dict(distance=d,p=float(rate),tie_mass=float(f),ideal_logical_error=float(logical),
                joint_tie_and_failure=float(joint),tie_given_failure=float(joint/logical),
                failure_given_tie=float(joint/f),relative_failure_risk=float(joint/(f*logical)),
                logical_pair_lower=float(b))


if __name__=="__main__":
    bounds=[toric_window(d,c) for c in (.2,.34,.5,1.)
            for d in (10,100,1000,10000,100000,1000000)]
    write_table("toric-dilute-bounds.csv",bounds)
    rows=[]
    for d in (2,3,4):
        with np.load(OUT/"raw"/f"toric{d}-spectra.npz") as source:
            counts=source["counts"]
        tied=leading(counts)[1].reshape(-1,4)==0
        for rate in (Fraction(1,50),Fraction(1,25),Fraction(3,50),Fraction(9,100)):
            rows.append(exact_joint(d,rate,counts,tied))
    write_table("toric-joint-exact.csv",rows)
