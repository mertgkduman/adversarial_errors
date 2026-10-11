"""Deterministic constructors for the v1 even-weight code suite."""

from __future__ import annotations

import numpy as np

from .models import CSSCode


def surface_code(distance: int = 3) -> CSSCode:
    """Periodic toric surface code with parameters [[2d^2, 2, d]]."""
    if distance < 2:
        raise ValueError("surface-code distance must be at least 2")
    d = int(distance)
    n = 2 * d * d

    def horizontal(x: int, y: int) -> int:
        return (y % d) * d + (x % d)

    def vertical(x: int, y: int) -> int:
        return d * d + (y % d) * d + (x % d)

    hx = np.zeros((d * d, n), dtype=np.uint8)
    hz = np.zeros((d * d, n), dtype=np.uint8)
    for y in range(d):
        for x in range(d):
            row = y * d + x
            hx[row, [horizontal(x, y), horizontal(x - 1, y), vertical(x, y), vertical(x, y - 1)]] = 1
            hz[row, [horizontal(x, y), horizontal(x, y + 1), vertical(x, y), vertical(x + 1, y)]] = 1
    return CSSCode(
        name=f"surface-toric-d{d}",
        hx=hx,
        hz=hz,
        metadata={"family": "surface", "geometry": "periodic-toric", "distance": d, "recipe": "surface-toric-v1"},
    )


def color_code(distance: int = 3) -> CSSCode:
    """Triangular 6.6.6 color code following the standard integer lattice recipe."""
    d = int(distance)
    if d < 3 or d % 2 == 0:
        raise ValueError("triangular color-code distance must be odd and at least 3")
    length = 3 * (d - 1) // 2
    data_points: list[tuple[int, int]] = []
    face_points: list[tuple[int, int]] = []
    ancilla_position = {0: 2, 1: 0, 2: 1}
    for y in range(length + 1):
        for x in range(2 * y, 4 * length - 2 * y + 1, 4):
            position = ((x // 2 - y) // 2) % 3
            if position == ancilla_position[y % 3]:
                face_points.append((x, y))
            else:
                data_points.append((x, y))
    index = {point: idx for idx, point in enumerate(data_points)}
    offsets = ((-2, 1), (2, 1), (4, 0), (2, -1), (-2, -1), (-4, 0))
    checks = np.zeros((len(face_points), len(data_points)), dtype=np.uint8)
    for row, (x, y) in enumerate(face_points):
        for dx, dy in offsets:
            qubit = index.get((x + dx, y + dy))
            if qubit is not None:
                checks[row, qubit] = 1
    return CSSCode(
        name=f"color-triangular-d{d}",
        hx=checks,
        hz=checks.copy(),
        metadata={"family": "color", "geometry": "triangular-6.6.6", "distance": d, "recipe": "color-666-v1"},
    )


def _cyclic_shift(size: int) -> np.ndarray:
    shift = np.zeros((size, size), dtype=np.uint8)
    for row in range(size):
        shift[row, (row + 1) % size] = 1
    return shift


def _gf2_matrix_sum(*matrices: np.ndarray) -> np.ndarray:
    result = np.zeros_like(matrices[0], dtype=np.uint8)
    for matrix in matrices:
        result ^= np.asarray(matrix, dtype=np.uint8)
    return result


def bb_code(size: int | str = 72) -> CSSCode:
    """Canonical BB [[72,12,6]] or gross [[144,12,12]] code."""
    key = str(size).lower().replace("[", "").replace("]", "").replace(" ", "")
    if key in {"72", "72,12,6", "bb72", "canonical"}:
        ell, m, label, expected_k, expected_distance = 6, 6, "bb-72", 12, 6
    elif key in {"144", "144,12,12", "bb144", "gross"}:
        ell, m, label, expected_k, expected_distance = 12, 6, "gross-144", 12, 12
    else:
        raise ValueError("supported BB codes are 72 ([[72,12,6]]) and 144 ([[144,12,12]])")
    x = np.kron(_cyclic_shift(ell), np.eye(m, dtype=np.uint8))
    y = np.kron(np.eye(ell, dtype=np.uint8), _cyclic_shift(m))
    a = _gf2_matrix_sum(np.linalg.matrix_power(x, 3), y, np.linalg.matrix_power(y, 2))
    b = _gf2_matrix_sum(np.linalg.matrix_power(y, 3), x, np.linalg.matrix_power(x, 2))
    hx = np.concatenate([a, b], axis=1)
    hz = np.concatenate([b.T, a.T], axis=1)
    code = CSSCode(
        name=label,
        hx=hx,
        hz=hz,
        metadata={
            "family": "bivariate-bicycle",
            "ell": ell,
            "m": m,
            "distance": expected_distance,
            "recipe": "A=x^3+y+y^2;B=y^3+x+x^2;Hx=[A|B];Hz=[B^T|A^T]",
            "recipe_version": 1,
        },
    )
    if code.k != expected_k:
        raise AssertionError(f"BB recipe produced k={code.k}, expected {expected_k}")
    return code


def named_code(name: str, distance: int | None = None) -> CSSCode:
    normalized = name.lower().replace("_", "-")
    if normalized in {"surface", "toric", "surface-toric"}:
        return surface_code(3 if distance is None else distance)
    if normalized in {"color", "colour", "color-triangular"}:
        return color_code(3 if distance is None else distance)
    if normalized in {"bb72", "bb-72", "72", "72-12-6"}:
        return bb_code(72)
    if normalized in {"bb144", "bb-144", "gross", "gross-144", "144", "144-12-12"}:
        return bb_code(144)
    raise ValueError(f"unknown code {name!r}")


def standard_suite() -> tuple[CSSCode, ...]:
    return (surface_code(3), color_code(3), bb_code(72), bb_code(144))

