"""Deterministic constructors for the v1 even-weight code suite."""

from __future__ import annotations

import itertools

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


def four_dimensional_toric_code(size: int = 2) -> CSSCode:
    """Periodic four-dimensional toric code with qubits on plaquettes.

    X checks live on edges and Z checks live on elementary cubes.  The L=2
    instance used by the exhaustive campaign has parameters [[96, 6, 4]].
    """
    length = int(size)
    if length < 2:
        raise ValueError("4D toric lattice size must be at least 2")
    coordinates = tuple(itertools.product(range(length), repeat=4))
    face_orientations = tuple(itertools.combinations(range(4), 2))
    face_index = {
        (coordinate, orientation): index
        for index, (coordinate, orientation) in enumerate(itertools.product(coordinates, face_orientations))
    }

    def shifted(coordinate: tuple[int, ...], axis: int, amount: int) -> tuple[int, ...]:
        result = list(coordinate)
        result[axis] = (result[axis] + amount) % length
        return tuple(result)

    hx = np.zeros((4 * length**4, len(face_index)), dtype=np.uint8)
    row = 0
    for coordinate in coordinates:
        for axis in range(4):
            for other in range(4):
                if other == axis:
                    continue
                orientation = tuple(sorted((axis, other)))
                hx[row, face_index[(coordinate, orientation)]] = 1
                hx[row, face_index[(shifted(coordinate, other, -1), orientation)]] = 1
            row += 1

    cube_orientations = tuple(itertools.combinations(range(4), 3))
    hz = np.zeros((len(coordinates) * len(cube_orientations), len(face_index)), dtype=np.uint8)
    row = 0
    for coordinate in coordinates:
        for cube_axes in cube_orientations:
            for face_axes in itertools.combinations(cube_axes, 2):
                normal = next(axis for axis in cube_axes if axis not in face_axes)
                hz[row, face_index[(coordinate, face_axes)]] = 1
                hz[row, face_index[(shifted(coordinate, normal, 1), face_axes)]] = 1
            row += 1

    code = CSSCode(
        name=f"toric-4d-l{length}",
        hx=hx,
        hz=hz,
        metadata={
            "family": "toric",
            "geometry": "periodic-4d-hypercubic",
            "lattice_size": length,
            "qubits": "plaquettes",
            "recipe": "4d-toric-plaquette-v1",
        },
    )
    if length == 2 and (code.n, code.k) != (96, 6):
        raise AssertionError(f"4D toric L=2 recipe produced [[{code.n},{code.k}]], expected [[96,6]]")
    return code


def x_cube_code(size: int = 3) -> CSSCode:
    """Periodic X-cube fracton code with qubits on cubic-lattice edges.

    Cube X checks have weight 12.  For each vertex there are three weight-4
    Z checks, one in each coordinate plane.  The encoded dimension is 6L-3.
    """
    length = int(size)
    if length < 2:
        raise ValueError("X-cube lattice size must be at least 2")
    coordinates = tuple(itertools.product(range(length), repeat=3))
    edge_index = {
        (coordinate, axis): index
        for index, (coordinate, axis) in enumerate(itertools.product(coordinates, range(3)))
    }

    def shifted(coordinate: tuple[int, ...], axis: int, amount: int) -> tuple[int, ...]:
        result = list(coordinate)
        result[axis] = (result[axis] + amount) % length
        return tuple(result)

    hx = np.zeros((length**3, len(edge_index)), dtype=np.uint8)
    for row, coordinate in enumerate(coordinates):
        for axis in range(3):
            transverse = [candidate for candidate in range(3) if candidate != axis]
            for offset_a in (0, 1):
                for offset_b in (0, 1):
                    base = shifted(shifted(coordinate, transverse[0], offset_a), transverse[1], offset_b)
                    hx[row, edge_index[(base, axis)]] = 1

    hz = np.zeros((3 * length**3, len(edge_index)), dtype=np.uint8)
    row = 0
    for coordinate in coordinates:
        for plane_normal in range(3):
            for axis in range(3):
                if axis == plane_normal:
                    continue
                hz[row, edge_index[(coordinate, axis)]] = 1
                hz[row, edge_index[(shifted(coordinate, axis, -1), axis)]] = 1
            row += 1

    code = CSSCode(
        name=f"x-cube-l{length}",
        hx=hx,
        hz=hz,
        metadata={
            "family": "fracton",
            "geometry": "periodic-x-cube",
            "lattice_size": length,
            "qubits": "edges",
            "recipe": "x-cube-edge-v1",
        },
    )
    expected_k = 6 * length - 3
    if code.k != expected_k:
        raise AssertionError(f"X-cube recipe produced k={code.k}, expected {expected_k}")
    return code


def _circulant_polynomial(size: int, exponents: tuple[int, ...]) -> np.ndarray:
    """Binary circulant representation of a polynomial modulo x**size - 1."""
    result = np.zeros((size, size), dtype=np.uint8)
    shift = _cyclic_shift(size)
    for exponent in exponents:
        result ^= np.linalg.matrix_power(shift, int(exponent) % size).astype(np.uint8)
    return result


def b1_lifted_product_code() -> CSSCode:
    """Published B1 [[882,24,18<=d<=24]] quasi-cyclic GHP/LP code.

    This is Appendix-B code B1 from Panteleev and Kalachev, Quantum 5,
    585 (2021), with lift size 63, the published 7x7 monomial matrix A,
    and B=(1+x+x^6)I_7.  Each X/Z generator has weight six.
    """
    lift = 63
    block_count = 7
    zero = np.zeros((lift, lift), dtype=np.uint8)
    one = _circulant_polynomial(lift, (0,))
    x27 = _circulant_polynomial(lift, (27,))
    x54 = _circulant_polynomial(lift, (54,))
    blocks: list[list[np.ndarray]] = []
    for row in range(block_count):
        block_row = [zero] * block_count
        block_row[row] = x27
        block_row[(row - 1) % block_count] = x54
        block_row[(row - 2) % block_count] = one
        blocks.append(block_row)
    a = np.block(blocks).astype(np.uint8)
    b = _circulant_polynomial(lift, (0, 1, 6))
    diagonal_b = np.kron(np.eye(block_count, dtype=np.uint8), b)
    hx = np.concatenate([a, diagonal_b], axis=1)
    hz = np.concatenate([np.kron(np.eye(block_count, dtype=np.uint8), b.T), a.T], axis=1)
    code = CSSCode(
        name="b1-lifted-product-882",
        hx=hx,
        hz=hz,
        metadata={
            "family": "lifted-product",
            "construction_name": "B1",
            "lift": lift,
            "distance_bounds": [18, 24],
            "a_recipe": "7x7: A[r,r]=x^27; A[r,r-1]=x^54; A[r,r-2]=1 (indices mod 7)",
            "b_recipe": "B=(1+x+x^6)I_7",
            "recipe": "panteleev-kalachev-b1-v1",
            "source": "arXiv:1904.02703v3 Appendix B, ghpc_3_3_N882_K24",
        },
    )
    if (code.n, code.k) != (882, 24):
        raise AssertionError(f"B1 recipe produced [[{code.n},{code.k}]], expected [[882,24]]")
    return code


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
    if normalized in {"4d-toric", "toric-4d", "t4"}:
        return four_dimensional_toric_code(2 if distance is None else distance)
    if normalized in {"x-cube", "xcube"}:
        return x_cube_code(3 if distance is None else distance)
    if normalized in {"b1", "b1-lifted-product", "lp-b1"}:
        return b1_lifted_product_code()
    raise ValueError(f"unknown code {name!r}")


def standard_suite() -> tuple[CSSCode, ...]:
    return (surface_code(3), color_code(3), bb_code(72), bb_code(144))
