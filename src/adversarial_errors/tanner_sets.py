"""Structural Tanner-set enumeration for binary CSS error sectors.

These graph properties do not imply failure of any particular decoder.  The
ordered check matrix determines the variable and check labels in every record.
"""

from __future__ import annotations

from collections import Counter
from dataclasses import dataclass
from itertools import combinations, permutations
from typing import Iterator, Literal

import numpy as np

from .algebra import binary_matrix
from .graph import prepare_binary_graph
from .models import CSSCode


@dataclass(frozen=True)
class TannerProfile:
    support: tuple[int, ...]
    odd_checks: tuple[int, ...]
    absorbing: bool
    elementary: bool
    fully_absorbing: bool
    variable_degrees: tuple[int, ...]
    check_degrees: tuple[tuple[int, int], ...]
    connected: bool


@dataclass(frozen=True)
class GeneratorSplit:
    generator_index: int
    first: tuple[int, ...]
    second: tuple[int, ...]
    symmetric: bool
    both_absorbing: bool
    isolated: bool


class TannerSector:
    """An ordered binary check matrix and its Tanner variable adjacency."""

    def __init__(self, checks: object) -> None:
        self.checks = binary_matrix(checks)
        self.checks.setflags(write=False)
        self.graph = prepare_binary_graph(self.checks)
        self._variable_checks = tuple(
            tuple(int(check) for check in np.flatnonzero(self.checks[:, variable]))
            for variable in range(self.graph.variable_count)
        )
        self._check_variables = tuple(
            tuple(int(variable) for variable in np.flatnonzero(row))
            for row in self.checks
        )
        self._neighbors = tuple(
            frozenset(
                other
                for check in self._variable_checks[variable]
                for other in self._check_variables[check]
                if other != variable
            )
            for variable in range(self.graph.variable_count)
        )

    def _support(self, support: object) -> tuple[int, ...]:
        try:
            raw = tuple(support)
        except TypeError as exc:
            raise ValueError("support must be an iterable of variable indices") from exc
        if any(isinstance(v, (bool, np.bool_)) or not isinstance(v, (int, np.integer)) for v in raw):
            raise ValueError("support indices must be integers")
        normalized = tuple(sorted(int(v) for v in raw))
        if len(set(normalized)) != len(normalized):
            raise ValueError("support indices must be distinct")
        if any(v < 0 or v >= self.graph.variable_count for v in normalized):
            raise ValueError("support index out of range")
        return normalized

    def components(self, support: object) -> tuple[tuple[int, ...], ...]:
        remaining = set(self._support(support))
        components = []
        while remaining:
            first = min(remaining)
            remaining.remove(first)
            frontier = [first]
            component = {first}
            while frontier:
                variable = frontier.pop()
                reached = self._neighbors[variable] & remaining
                remaining.difference_update(reached)
                component.update(reached)
                frontier.extend(reached)
            components.append(tuple(sorted(component)))
        return tuple(components)

    def connected_supports(self, max_size: int) -> Iterator[tuple[int, ...]]:
        """Yield every nonempty connected support up to the given size once.

        A connected set has a connected subset one variable smaller, so
        extending every layer by a neighboring variable is complete.
        """
        if isinstance(max_size, bool) or not isinstance(max_size, (int, np.integer)) or max_size < 1:
            raise ValueError("max_size must be a positive integer")
        layer = {(v,) for v in range(self.graph.variable_count)}
        for size in range(1, int(max_size) + 1):
            yield from sorted(layer)
            if size == max_size or not layer:
                break
            following = set()
            for support in layer:
                boundary = set().union(*(self._neighbors[v] for v in support))
                boundary.difference_update(support)
                following.update(tuple(sorted((*support, v))) for v in boundary)
            layer = following

    def profile(self, support: object) -> TannerProfile:
        selected = self._support(support)
        if not selected:
            raise ValueError("support must be nonempty")
        degrees: Counter[int] = Counter()
        for variable in selected:
            degrees.update(self._variable_checks[variable])
        odd = frozenset(check for check, degree in degrees.items() if degree % 2)
        variable_degrees = tuple(len(self._variable_checks[v]) for v in selected)
        absorbing = all(
            degree > 2 * sum(check in odd for check in self._variable_checks[v])
            for v, degree in zip(selected, variable_degrees, strict=True)
        )
        fully_absorbing = absorbing and all(
            len(checks) > 2 * sum(check in odd for check in checks)
            for v, checks in enumerate(self._variable_checks)
            if v not in selected
        )
        return TannerProfile(
            support=selected,
            odd_checks=tuple(sorted(odd)),
            absorbing=absorbing,
            elementary=all(degree <= 2 for degree in degrees.values()),
            fully_absorbing=fully_absorbing,
            variable_degrees=variable_degrees,
            check_degrees=tuple(sorted(degrees.items())),
            connected=len(self.components(selected)) == 1,
        )

    def isomorphic_halves(self, first: object, second: object) -> bool:
        """Compare induced bipartite graphs after matching odd-check IDs.

        Once the odd check neighborhoods are equal as sets, either check class
        may be permuted during the graph isomorphism.  Check multiplicities,
        check parity, and the two bipartition classes are preserved.
        """
        left = self._support(first)
        right = self._support(second)
        if not left or len(left) != len(right) or set(left) & set(right):
            return False
        left_profile, right_profile = self.profile(left), self.profile(right)
        if left_profile.odd_checks != right_profile.odd_checks:
            return False

        def signatures(columns: tuple[int, ...]) -> Counter[tuple[bool, tuple[int, ...]]]:
            patterns: Counter[tuple[bool, tuple[int, ...]]] = Counter()
            for row in self.checks:
                pattern = tuple(int(row[v]) for v in columns)
                degree = sum(pattern)
                if degree:
                    patterns[(bool(degree % 2), pattern)] += 1
            return patterns

        target = signatures(right)
        return any(signatures(order) == target for order in permutations(left))


def generator_splits(code: CSSCode, sector: Literal["x", "z"]) -> Iterator[GeneratorSplit]:
    """Enumerate unordered balanced partitions of each even CSS generator."""
    if sector not in {"x", "z"}:
        raise ValueError("sector must be 'x' or 'z'")
    generators = code.hx if sector == "x" else code.hz
    tanner = TannerSector(code.hz if sector == "x" else code.hx)
    for index, row in enumerate(generators):
        support = tuple(int(v) for v in np.flatnonzero(row))
        if not support or len(support) % 2:
            continue
        support_set = set(support)
        touched = {check for v in support for check in tanner._variable_checks[v]}
        isolated = all(set(tanner._check_variables[check]) <= support_set for check in touched)
        for first in combinations(support, len(support) // 2):
            second = tuple(v for v in support if v not in first)
            if first > second:
                continue
            first_profile = tanner.profile(first)
            second_profile = tanner.profile(second)
            if first_profile.odd_checks != second_profile.odd_checks:
                raise ValueError("CSS generator halves have inconsistent syndromes")
            yield GeneratorSplit(
                generator_index=index,
                first=first,
                second=second,
                symmetric=tanner.isomorphic_halves(first, second),
                both_absorbing=first_profile.absorbing and second_profile.absorbing,
                isolated=isolated,
            )
