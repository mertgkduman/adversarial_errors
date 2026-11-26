"""Small, deterministic GF(2) and Pauli algebra utilities."""

from __future__ import annotations

import hashlib
from bisect import insort
from collections.abc import Iterable

import numpy as np
from numpy.typing import NDArray

BinaryArray = NDArray[np.uint8]


def binary_matrix(value: object, *, ndim: int = 2) -> BinaryArray:
    """Return a copied uint8 GF(2) array, rejecting non-binary input."""
    array = np.asarray(value)
    if array.ndim != ndim:
        raise ValueError(f"expected a {ndim}-dimensional array, got {array.ndim}")
    if not np.all((array == 0) | (array == 1)):
        raise ValueError("GF(2) arrays may contain only 0 and 1")
    return np.asarray(array, dtype=np.uint8).copy()


def phase_free_pauli_matrix(value: object, *, ndim: int = 2) -> BinaryArray:
    """Return an owned I/X/Z/Y array after validating the original values."""
    array = np.asarray(value)
    if array.ndim != ndim:
        raise ValueError(f"expected a {ndim}-dimensional array, got {array.ndim}")
    if not np.issubdtype(array.dtype, np.integer):
        raise ValueError("phase-free Pauli arrays must use an integer dtype")
    if np.any(array < 0) or np.any(array > 3):
        raise ValueError("Pauli values must use I=0, X=1, Z=2, Y=3")
    return np.asarray(array, dtype=np.uint8).copy()


def gf2_rref(matrix: object) -> tuple[BinaryArray, tuple[int, ...]]:
    a = binary_matrix(matrix)
    rows, cols = a.shape
    pivot_cols: list[int] = []
    pivot_row = 0
    for col in range(cols):
        candidates = np.flatnonzero(a[pivot_row:, col])
        if candidates.size == 0:
            continue
        selected = pivot_row + int(candidates[0])
        if selected != pivot_row:
            a[[pivot_row, selected]] = a[[selected, pivot_row]]
        for row in range(rows):
            if row != pivot_row and a[row, col]:
                a[row] ^= a[pivot_row]
        pivot_cols.append(col)
        pivot_row += 1
        if pivot_row == rows:
            break
    return a, tuple(pivot_cols)


def gf2_rank(matrix: object) -> int:
    return len(gf2_rref(matrix)[1])


def gf2_row_basis(matrix: object) -> BinaryArray:
    rref, pivots = gf2_rref(matrix)
    return rref[: len(pivots)].copy()


def gf2_nullspace(matrix: object) -> BinaryArray:
    a = binary_matrix(matrix)
    rref, pivots = gf2_rref(a)
    free = [col for col in range(a.shape[1]) if col not in pivots]
    basis = np.zeros((len(free), a.shape[1]), dtype=np.uint8)
    for row, free_col in enumerate(free):
        basis[row, free_col] = 1
        for pivot_row, pivot_col in enumerate(pivots):
            basis[row, pivot_col] = rref[pivot_row, free_col]
    return basis


def gf2_inverse(matrix: object) -> BinaryArray:
    a = binary_matrix(matrix)
    if a.shape[0] != a.shape[1]:
        raise ValueError("GF(2) inverse requires a square matrix")
    size = a.shape[0]
    augmented = np.concatenate([a, np.eye(size, dtype=np.uint8)], axis=1)
    rref, pivots = gf2_rref(augmented)
    if tuple(range(size)) != pivots[:size]:
        raise ValueError("matrix is singular over GF(2)")
    return rref[:, size:]


def in_row_space(vector: object, matrix: object) -> bool:
    v = binary_matrix(vector, ndim=1)
    m = binary_matrix(matrix)
    if v.shape[0] != m.shape[1]:
        raise ValueError("vector and matrix width differ")
    return gf2_rank(np.vstack([m, v])) == gf2_rank(m)


def quotient_basis(space: object, subspace: object) -> BinaryArray:
    """Choose deterministic representatives spanning space/subspace."""
    candidates = gf2_row_basis(space)
    base = gf2_row_basis(subspace)
    if candidates.size and candidates.shape[1] != base.shape[1]:
        raise ValueError("space and subspace must have the same width")
    echelon = {int(np.flatnonzero(row)[0]): row for row in base}
    pivots = sorted(echelon)
    chosen: list[BinaryArray] = []
    for candidate in candidates:
        # Retain the original row as the representative. Its residual only
        # determines whether it extends the span and provides the next pivot.
        residual = candidate.copy()
        for pivot in pivots:
            if residual[pivot]:
                residual ^= echelon[pivot]
        nonzero = np.flatnonzero(residual)
        if nonzero.size:
            pivot = int(nonzero[0])
            echelon[pivot] = residual
            insort(pivots, pivot)
            chosen.append(candidate.copy())
    width = candidates.shape[1]
    return np.asarray(chosen, dtype=np.uint8).reshape((-1, width))


def css_logicals(hx: object, hz: object) -> tuple[BinaryArray, BinaryArray]:
    """Return paired logical-X and logical-Z row bases for a CSS code."""
    x_checks = binary_matrix(hx)
    z_checks = binary_matrix(hz)
    logical_x = quotient_basis(gf2_nullspace(z_checks), x_checks)
    logical_z = quotient_basis(gf2_nullspace(x_checks), z_checks)
    if logical_x.shape[0] != logical_z.shape[0]:
        raise ValueError("CSS quotient dimensions disagree")
    if logical_x.shape[0] == 0:
        return logical_x, logical_z
    pairing = (logical_x @ logical_z.T) & 1
    transform = gf2_inverse(pairing).T
    paired_z = (transform @ logical_z) & 1
    if not np.array_equal((logical_x @ paired_z.T) & 1, np.eye(logical_x.shape[0], dtype=np.uint8)):
        raise AssertionError("failed to pair CSS logical operators")
    return logical_x, paired_z


def css_commutes(hx: object, hz: object) -> bool:
    x_checks = binary_matrix(hx)
    z_checks = binary_matrix(hz)
    return bool(np.all(((x_checks @ z_checks.T) & 1) == 0))


def binary_syndrome(checks: object, error: object) -> BinaryArray:
    h = binary_matrix(checks)
    e = binary_matrix(error, ndim=1)
    if h.shape[1] != e.shape[0]:
        raise ValueError("check matrix and error width differ")
    return np.asarray((h @ e) & 1, dtype=np.uint8)


def pauli_x(paulis: object) -> BinaryArray:
    p = np.asarray(paulis, dtype=np.uint8)
    if np.any(p > 3):
        raise ValueError("Pauli values must use I=0, X=1, Z=2, Y=3")
    return p & 1


def pauli_z(paulis: object) -> BinaryArray:
    p = np.asarray(paulis, dtype=np.uint8)
    if np.any(p > 3):
        raise ValueError("Pauli values must use I=0, X=1, Z=2, Y=3")
    return (p >> 1) & 1


def pauli_syndrome(checks: object, error: object) -> BinaryArray:
    h = np.asarray(checks, dtype=np.uint8)
    e = np.asarray(error, dtype=np.uint8)
    if h.ndim != 2 or e.ndim != 1 or h.shape[1] != e.shape[0]:
        raise ValueError("invalid Pauli check/error shapes")
    anti = (pauli_x(h) @ pauli_z(e) + pauli_z(h) @ pauli_x(e)) & 1
    return np.asarray(anti, dtype=np.uint8)


def css_pauli_checks(hx: object, hz: object) -> NDArray[np.uint8]:
    x_checks = binary_matrix(hx)
    z_checks = binary_matrix(hz)
    if x_checks.shape[1] != z_checks.shape[1]:
        raise ValueError("CSS matrices must have equal width")
    return np.vstack([x_checks, 2 * z_checks]).astype(np.uint8)


def stable_array_hash(*arrays: object, labels: Iterable[str] = ()) -> str:
    digest = hashlib.sha256()
    for label in labels:
        digest.update(str(label).encode("utf-8"))
        digest.update(b"\0")
    for value in arrays:
        array = np.ascontiguousarray(np.asarray(value))
        digest.update(str(array.dtype).encode("ascii"))
        digest.update(str(array.shape).encode("ascii"))
        digest.update(array.tobytes())
    return digest.hexdigest()
