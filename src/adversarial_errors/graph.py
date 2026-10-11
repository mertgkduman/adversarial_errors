"""Deterministic prepared Tanner graphs shared by binary BP and BP4."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
from numpy.typing import NDArray

from .algebra import binary_matrix, stable_array_hash


@dataclass(frozen=True)
class PreparedGraph:
    check_count: int
    variable_count: int
    check_ptr: NDArray[np.int64]
    edge_check: NDArray[np.int64]
    edge_var: NDArray[np.int64]
    edge_local: NDArray[np.uint8]
    var_ptr: NDArray[np.int64]
    var_edges: NDArray[np.int64]
    graph_hash: str

    @property
    def edge_count(self) -> int:
        return int(self.edge_var.size)

    def check_edges(self, check: int) -> NDArray[np.int64]:
        return np.arange(self.check_ptr[check], self.check_ptr[check + 1], dtype=np.int64)

    def variable_edges(self, variable: int) -> NDArray[np.int64]:
        return self.var_edges[self.var_ptr[variable] : self.var_ptr[variable + 1]]


def _prepare(values: NDArray[np.uint8], *, kind: str) -> PreparedGraph:
    checks, variables = values.shape
    edge_check: list[int] = []
    edge_var: list[int] = []
    edge_local: list[int] = []
    check_ptr = [0]
    for check in range(checks):
        for variable in np.flatnonzero(values[check]):
            edge_check.append(check)
            edge_var.append(int(variable))
            edge_local.append(int(values[check, variable]))
        check_ptr.append(len(edge_var))
    edge_check_array = np.asarray(edge_check, dtype=np.int64)
    edge_var_array = np.asarray(edge_var, dtype=np.int64)
    edge_local_array = np.asarray(edge_local, dtype=np.uint8)
    var_lists: list[list[int]] = [[] for _ in range(variables)]
    for edge, variable in enumerate(edge_var):
        var_lists[variable].append(edge)
    var_ptr = [0]
    var_edges: list[int] = []
    for edges in var_lists:
        var_edges.extend(edges)
        var_ptr.append(len(var_edges))
    arrays = (
        np.asarray(check_ptr, dtype=np.int64),
        edge_check_array,
        edge_var_array,
        edge_local_array,
        np.asarray(var_ptr, dtype=np.int64),
        np.asarray(var_edges, dtype=np.int64),
    )
    for array in arrays:
        array.setflags(write=False)
    return PreparedGraph(
        check_count=checks,
        variable_count=variables,
        check_ptr=arrays[0],
        edge_check=arrays[1],
        edge_var=arrays[2],
        edge_local=arrays[3],
        var_ptr=arrays[4],
        var_edges=arrays[5],
        graph_hash=stable_array_hash(values, labels=("prepared-graph-v1", kind)),
    )


def prepare_binary_graph(check_matrix: object) -> PreparedGraph:
    return _prepare(binary_matrix(check_matrix), kind="binary")


def prepare_pauli_graph(check_matrix: object) -> PreparedGraph:
    values = np.asarray(check_matrix, dtype=np.uint8)
    if values.ndim != 2 or np.any(values > 3):
        raise ValueError("Pauli checks must be a two-dimensional I/X/Z/Y array")
    return _prepare(values, kind="pauli")

