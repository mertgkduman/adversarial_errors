import math
from fractions import Fraction
from itertools import product
from pathlib import Path
import shutil
import subprocess
import sys

import numpy as np
import pytest

from adversarial_errors.affine_posterior import AffineSpace, HistogramKernel, exact_counts, iid_mass, low_weight_support, packed


@pytest.fixture(scope="module")
def kernel(tmp_path_factory):
    compiler = shutil.which("g++")
    if not compiler:
        pytest.skip("native affine histogram smoke needs g++")
    source = Path(__file__).resolve().parents[1]/"scripts/affine_weight_histogram.cpp"
    target = tmp_path_factory.mktemp("affine-histogram")/"histogram.so"
    subprocess.run([compiler,"-std=c++20","-O2","-fopenmp","-shared","-fPIC",str(source),"-o",str(target)],check=True)
    return HistogramKernel(target,2)


def test_integer_primal_and_signed_dual_match_complete_binary_space(kernel):
    rng = np.random.default_rng(26)
    for n in (4,7,9,10):
        h = rng.integers(2,size=(3,n),dtype=np.uint8)
        h = np.vstack((h,h[0]^h[1]))
        candidates = np.asarray(list(product((0,1),repeat=n)),dtype=np.uint8)
        for pattern in (candidates[0],candidates[-2],candidates[len(candidates)//3]):
            s = (h@pattern) & 1
            valid = candidates[np.all(((candidates@h.T) & 1)==s,axis=1)]
            for pins in ((),((0,0),(2,1))):
                matched = valid
                for index,value in pins:
                    matched = matched[matched[:,index]==value]
                expected = tuple(np.bincount(matched.sum(axis=1).astype(int),minlength=n+1))
                for prefer in ("primal","dual"):
                    counts,_ = exact_counts(kernel,h,s,pins=pins,prefer=prefer)
                    assert counts == expected
                    mass = iid_mass(counts,".06")
                    assert math.isclose(float(mass),sum(.06**int(w)*.94**(n-int(w))
                                                        for w in matched.sum(axis=1)),rel_tol=1e-12)
                    assert isinstance(mass,Fraction)
            low = low_weight_support(h,s,7)
            assert {r.tobytes() for r in low} == {r.tobytes() for r in valid if r.sum() <= 7}
            assert len(low) == len({r.tobytes() for r in low})


def test_packed_affine_expansion_preserves_syndrome_and_ordered_free_bits(kernel):
    rng = np.random.default_rng(44)
    for n in (74,235,882):
        h = rng.integers(2,size=(7,n),dtype=np.uint8)
        initial = rng.integers(2,size=n,dtype=np.uint8)
        s = (h@initial)&1
        space = AffineSpace.reduce(h,s,rng.permutation(n))
        free,offset,basis = space.basis()
        flips = rng.random((37,len(free))) < .023
        expanded = kernel.expand(packed(initial),packed(basis),flips)
        expanded = np.unpackbits(expanded.view(np.uint8),bitorder="little",axis=1)[:,:n]
        assert np.array_equal(expanded[:,free],initial[free]^flips)
        assert np.all(((expanded@h.T)&1)==s)
        assert np.all(((h@offset)&1)==s)


def test_conditioned_chart_densities_are_normalized_on_their_cells():
    pytest.importorskip("bp_registry")
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"scripts"))
    from adversarial_errors.codes import color_code
    from estimate_posterior_scale import groups_for, masks, proposal_bank

    code = color_code()
    chosen = np.zeros(code.n,dtype=np.uint8)
    chosen[0] = 1
    target = (code.hz@chosen)&1
    case = dict(chosen=chosen,centers=chosen[None,:],target=target,pins=((0,1),))
    support = low_weight_support(code.hz,target,7)
    errors = packed(support)
    categories = groups_for(errors,masks(code,case))
    for proposal in proposal_bank(code,case,support,np.random.default_rng(7),refine=True):
        inside = (categories & proposal.domain) == proposal.domain
        assert math.isclose(float(np.exp(proposal.log_density(errors[inside])).sum()),1.,abs_tol=1e-12)


def test_residual_effective_sample_size_survives_underflow():
    from scripts.estimate_posterior_scale import log_weight_moments

    logs = np.array([-600.,-601.])
    assert np.sum(np.exp(logs)**2) == 0.
    first,second,peak = log_weight_moments(logs)
    expected = (1+math.exp(-1.))**2/(1+math.exp(-2.))
    assert math.isclose(math.exp(2*first-second),expected,rel_tol=1e-12)
    assert math.isclose(math.exp(peak-first),1/(1+math.exp(-1.)),rel_tol=1e-12)
