"""Validated code models shared by generators and experiments."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
from numpy.typing import NDArray

from .algebra import (
    binary_matrix,
    css_commutes,
    css_logicals,
    css_pauli_checks,
    gf2_rank,
    gf2_row_basis,
    phase_free_pauli_matrix,
    stable_array_hash,
)


@dataclass(frozen=True)
class CSSCode:
    """A phase-free CSS stabilizer code with recomputed invariants."""

    name: str
    hx: NDArray[np.uint8]
    hz: NDArray[np.uint8]
    metadata: dict[str, Any] = field(default_factory=dict)
    rank_x: int = field(init=False)
    rank_z: int = field(init=False)
    k: int = field(init=False)
    logical_x: NDArray[np.uint8] = field(init=False, repr=False)
    logical_z: NDArray[np.uint8] = field(init=False, repr=False)
    matrix_hash: str = field(init=False)
    canonical_hash: str = field(init=False)

    @classmethod
    def from_pauli_checks(
        cls,
        name: str,
        checks: object,
        *,
        metadata: dict[str, Any] | None = None,
    ) -> CSSCode:
        """Construct a CSS code from pure-X and pure-Z phase-free checks."""
        paulis = phase_free_pauli_matrix(checks)
        if paulis.shape[1] == 0:
            raise ValueError("phase-free Pauli checks must have positive width")
        if np.any(paulis == 3):
            raise ValueError("Y-containing rows are not CSS-compatible")
        has_x = np.any(paulis == 1, axis=1)
        has_z = np.any(paulis == 2, axis=1)
        if np.any(~has_x & ~has_z):
            raise ValueError("all-identity generator rows are not allowed")
        if np.any(has_x & has_z):
            raise ValueError("mixed X/Z rows are not CSS-compatible")
        hx = np.asarray(paulis[has_x] == 1, dtype=np.uint8)
        hz = np.asarray(paulis[has_z] == 2, dtype=np.uint8)
        return cls(name=name, hx=hx, hz=hz, metadata={} if metadata is None else dict(metadata))

    def __post_init__(self) -> None:
        hx = binary_matrix(self.hx)
        hz = binary_matrix(self.hz)
        if hx.shape[1] == 0 or hx.shape[1] != hz.shape[1]:
            raise ValueError("CSS matrices must have the same positive width")
        if not css_commutes(hx, hz):
            raise ValueError("CSS X and Z checks do not commute")
        rank_x = gf2_rank(hx)
        rank_z = gf2_rank(hz)
        k = hx.shape[1] - rank_x - rank_z
        if k < 0:
            raise ValueError("invalid CSS ranks")
        logical_x, logical_z = css_logicals(hx, hz)
        if logical_x.shape != (k, hx.shape[1]) or logical_z.shape != (k, hx.shape[1]):
            raise ValueError("logical basis dimension does not match encoded dimension")
        hx.setflags(write=False)
        hz.setflags(write=False)
        logical_x.setflags(write=False)
        logical_z.setflags(write=False)
        object.__setattr__(self, "hx", hx)
        object.__setattr__(self, "hz", hz)
        object.__setattr__(self, "rank_x", rank_x)
        object.__setattr__(self, "rank_z", rank_z)
        object.__setattr__(self, "k", k)
        object.__setattr__(self, "logical_x", logical_x)
        object.__setattr__(self, "logical_z", logical_z)
        object.__setattr__(
            self,
            "matrix_hash",
            stable_array_hash(hx, hz, labels=("css-code-v1", self.name)),
        )
        object.__setattr__(
            self,
            "canonical_hash",
            stable_array_hash(
                gf2_row_basis(hx),
                gf2_row_basis(hz),
                labels=("css-code-row-spaces-v1",),
            ),
        )

    @property
    def n(self) -> int:
        return int(self.hx.shape[1])

    @property
    def pauli_checks(self) -> NDArray[np.uint8]:
        return css_pauli_checks(self.hx, self.hz)

    def validation_record(self) -> dict[str, Any]:
        x_weights = self.hx.sum(axis=1).astype(int)
        z_weights = self.hz.sum(axis=1).astype(int)
        return {
            "name": self.name,
            "n": self.n,
            "k": self.k,
            "rank_x": self.rank_x,
            "rank_z": self.rank_z,
            "x_checks": int(self.hx.shape[0]),
            "z_checks": int(self.hz.shape[0]),
            "all_checks_even": bool(np.all(x_weights % 2 == 0) and np.all(z_weights % 2 == 0)),
            "x_check_weights": sorted(set(x_weights.tolist())),
            "z_check_weights": sorted(set(z_weights.tolist())),
            "matrix_hash": self.matrix_hash,
            "canonical_hash": self.canonical_hash,
            "logical_pairs": int(self.logical_x.shape[0]),
            "metadata": dict(self.metadata),
        }
