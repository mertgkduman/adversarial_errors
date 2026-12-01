"""Non-surface CSS fixtures for short-budget code-capacity studies.

Distance entries are published parameters unless explicitly marked as bounds or
unknown; constructors independently validate commutation, ranks and logical bases.
The small exploratory fixtures reproduce the Phase 14 matrices and names exactly.
"""
from functools import lru_cache

import numpy as np

from adversarial_errors.codes import (
    _bivariate_matrix, b1_lifted_product_code, bb_code, color_code,
    cyclic_hgp_code, generalized_bicycle_code, lp_tanner_code,
)
from adversarial_errors.models import CSSCode

# Suggested iteration caps are computational study tiers, not distance claims.
PANEL = {
    "bb18": {"n": 18, "k": 4, "distance": 4, "family": "exploratory bivariate bicycle", "budget": 10},
    "hgp3": {"n": 18, "k": 8, "distance": 2, "family": "exploratory hypergraph product", "budget": 10},
    "color": {"n": 7, "k": 1, "distance": 3, "family": "color", "budget": 10},
    "bb72": {"n": 72, "k": 12, "distance": 6, "family": "bivariate bicycle", "budget": 15},
    "bb90": {"n": 90, "k": 8, "distance": 10, "family": "bivariate bicycle", "budget": 15},
    "bb108": {"n": 108, "k": 8, "distance": 10, "family": "bivariate bicycle", "budget": 15},
    "bb144": {"n": 144, "k": 12, "distance": 12, "family": "bivariate bicycle", "budget": 20},
    "bb288": {"n": 288, "k": 12, "distance": 18, "family": "bivariate bicycle", "budget": 20},
    "gb126": {"n": 126, "k": 12, "distance": 10, "family": "generalized bicycle", "budget": 15},
    "gb154": {"n": 154, "k": 6, "distance": 16, "family": "generalized bicycle", "budget": 20},
    "gb254": {"n": 254, "k": 28, "distance": None, "distance_bounds": [14, 20], "family": "generalized bicycle", "budget": 20},
    "hgp450": {"n": 450, "k": 32, "distance": 8, "family": "hypergraph product", "budget": 20},
    "b1": {"n": 882, "k": 24, "distance": None, "distance_bounds": [18, 24], "family": "lifted product", "budget": 20},
    "lp1054": {"n": 1054, "k": 140, "distance": 20, "family": "lifted product", "budget": 20},
}


@lru_cache(maxsize=None)
def code_named(name: str) -> CSSCode:
    """Return a validated code, retaining Phase 14 matrix and name identities."""
    if name not in PANEL:
        raise ValueError(f"unknown non-surface fixture {name!r}")
    if name == "bb18":
        a = _bivariate_matrix(3, 3, (("1", 0), ("x", 1), ("y", 1)))
        b = _bivariate_matrix(3, 3, (("1", 0), ("x", 2), ("y", 2)))
        code = CSSCode("bb18-exploratory", np.hstack((a, b)), np.hstack((b.T, a.T)))
    elif name == "hgp3":
        eye = np.eye(3, dtype=np.uint8)
        h = eye ^ np.roll(eye, 1, axis=1) ^ np.roll(eye, 2, axis=1)
        code = CSSCode("hgp3", np.hstack((np.kron(h, eye), np.kron(eye, h.T))),
                       np.hstack((np.kron(eye, h), np.kron(h.T, eye))))
    elif name == "color":
        code = color_code(3)
    elif name.startswith("bb"):
        code = bb_code(int(name[2:]))
    elif name.startswith("gb"):
        code = generalized_bicycle_code({"gb126": "coprime-bb-126", "gb154": "coprime-bb-154", "gb254": "gb-254"}[name])
    elif name == "hgp450":
        code = cyclic_hgp_code()
    elif name == "b1":
        code = b1_lifted_product_code()
    else:
        code = lp_tanner_code()
    expected = PANEL[name]
    if (code.n, code.k) != (expected["n"], expected["k"]):
        raise AssertionError(f"{name} produced [[{code.n},{code.k}]], expected [[{expected['n']},{expected['k']}]]")
    return code


def describe_code(name: str) -> dict:
    """Return panel parameters plus raw and row-space matrix identities."""
    code = code_named(name)
    return {"id": name, **PANEL[name], "matrix_hash": code.matrix_hash,
            "canonical_hash": code.canonical_hash, "source": code.metadata.get("source")}


def classify(code: CSSCode, error: np.ndarray, correction: np.ndarray) -> str:
    """Classify a Pauli correction, checking both syndrome and logical sectors.

    Pauli representation is 0=I, 1=X, 2=Z, 3=Y. Returns syndrome_failure,
    logical_failure, stabilizer_equivalent, or exact_representative.
    """
    error, correction = np.asarray(error), np.asarray(correction)
    for word in (error, correction):
        if word.shape != (code.n,) or word.dtype.kind not in "uib" or np.any(word > 3) or np.any(word < 0):
            raise ValueError("Pauli words must be length n integer arrays with entries 0..3")
    delta = error.astype(np.uint8) ^ correction.astype(np.uint8)
    x, z = delta & 1, delta >> 1
    if np.any((code.hz @ x) & 1) or np.any((code.hx @ z) & 1):
        return "syndrome_failure"
    if np.any((code.logical_z @ x) & 1) or np.any((code.logical_x @ z) & 1):
        return "logical_failure"
    return "stabilizer_equivalent" if np.any(delta) else "exact_representative"
