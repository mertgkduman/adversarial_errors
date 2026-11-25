import math
from pathlib import Path
import sys

import numpy as np
import pytest

pytest.importorskip("bp_registry")
sys.path.insert(0, str(Path(__file__).resolve().parents[1]/"scripts"))

from adversarial_errors.codes import color_code
from run_controller_mechanisms import ExactSyndrome, exact_fibers


def test_complete_binary_syndrome_mass_and_event_conditioning():
    code = color_code()
    p = .06
    fibers = exact_fibers(code)
    assert len(fibers) == 8
    assert sum(len(support) for _,support in fibers) == 2**code.n
    total = 0.
    for target, support in fibers:
        oracle = ExactSyndrome(code,target,support,p)
        total += oracle.probability
        weights = np.count_nonzero(support,axis=1)
        joint = p**weights*(1-p)**(code.n-weights)
        assert math.isclose(oracle.probability,float(joint.sum()),rel_tol=1e-13)
        assert math.isclose(float(oracle.class_masses.sum()),1.,abs_tol=1e-13)
        pin = support[:,0] == 1
        restricted = oracle.event(None,mask=pin)
        assert math.isclose(restricted["original_mass_retained"],float(joint[pin].sum()/joint.sum()))
        if pin.any():
            in_map = oracle.map_classes[oracle.class_indices]
            assert math.isclose(restricted["map_class_mass"],float(joint[pin & in_map].sum()/joint[pin].sum()))
    assert math.isclose(total,1.,abs_tol=1e-13)
