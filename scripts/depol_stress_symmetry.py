"""Equitable Tanner partitions for homogeneous flooding under depolarizing noise."""

from __future__ import annotations

from collections import Counter, defaultdict

import numpy as np

from adversarial_errors.algebra import binary_matrix


def _adjacency(edges):
    rows, columns = np.nonzero(edges)
    degrees = np.bincount(rows, minlength=len(edges))
    neighbors = np.full((len(edges), int(degrees.max(initial=0))), -1, dtype=np.intp)
    letters = np.zeros_like(neighbors)
    positions = np.arange(len(rows)) - np.repeat(np.cumsum(degrees) - degrees, degrees)
    neighbors[rows, positions] = columns
    letters[rows, positions] = edges[rows, columns]
    return neighbors, letters


class _Tanner:
    def __init__(self, edges):
        self.edges = edges
        self.checks = _adjacency(edges)
        self.variables = _adjacency(edges.T)
        self.stride = max(edges.shape) + 1

    def _refine(self, old, other, adjacency):
        neighbors, letters = adjacency
        colored_neighbors = letters * self.stride + np.append(other, -1)[neighbors]
        signatures = np.column_stack((old, np.sort(colored_neighbors, axis=1)))
        _, labels = np.unique(signatures, axis=0, return_inverse=True)
        return labels.ravel()

    def partition(self, syndrome):
        checks = syndrome
        variables = np.zeros(self.edges.shape[1], dtype=np.intp)
        while True:
            new_checks = self._refine(checks, variables, self.checks)
            new_variables = self._refine(variables, new_checks, self.variables)
            # The old color is part of every signature, so no cells merge.
            if (len(np.unique(checks)) == len(np.unique(new_checks))
                    and len(np.unique(variables)) == len(np.unique(new_variables))):
                return new_checks, new_variables
            checks, variables = new_checks, new_variables


def _quotient_witness(checks, colors, syndrome):
    """Return check indices with zero quotient row sum and odd observed parity."""
    quotient_t = np.zeros((int(colors.max()) + 1, len(checks)), dtype=np.uint8)
    np.bitwise_xor.at(quotient_t, colors, checks.T)
    rows = np.packbits(quotient_t.T, axis=1, bitorder="little")
    pivots = {}
    for i, (raw, observed) in enumerate(zip(rows, syndrome, strict=True)):
        row, parity, provenance = int.from_bytes(raw.tobytes(), "little"), int(observed), 1 << i
        while row:
            pivot = row.bit_length()
            if pivot not in pivots:
                pivots[pivot] = row, parity, provenance
                break
            basis_row, basis_parity, basis_indices = pivots[pivot]
            row ^= basis_row
            parity ^= basis_parity
            provenance ^= basis_indices
        if not row and parity:
            return [j for j in range(len(checks)) if (provenance >> j) & 1]
    return None


class CSSSymmetry:
    """Cache the three Tanner graphs for repeated syndromes on a fixed CSS code."""

    def __init__(self, code):
        self.hx, self.hz = code.hx, code.hz
        self.joint = _Tanner(code.pauli_checks)
        self.x_checks = _Tanner(code.hx)
        self.z_checks = _Tanner(code.hz)

    def certify(self, s_full):
        """Use the ordered syndrome of Hx followed by Hz checks."""
        syndrome = binary_matrix(s_full, ndim=1)
        if len(syndrome) != len(self.hx) + len(self.hz):
            raise ValueError("syndrome width differs from the number of ordered CSS checks")
        sx, sz = syndrome[:len(self.hx)], syndrome[len(self.hx):]

        joint_rows, joint_sites = self.joint.partition(syndrome)
        hx_rows, hx_sites = self.x_checks.partition(sx)
        hz_rows, hz_sites = self.z_checks.partition(sz)
        joint_hx = _quotient_witness(self.hx, joint_sites, sx)
        joint_hz = _quotient_witness(self.hz, joint_sites, sz)
        sector_hx = _quotient_witness(self.hx, hx_sites, sx)
        sector_hz = _quotient_witness(self.hz, hz_sites, sz)
        q4_obstructed = joint_hx is not None or joint_hz is not None
        sector_obstructed = sector_hx is not None or sector_hz is not None
        return {
            "q4_obstructed": q4_obstructed,
            "sector_obstructed": sector_obstructed,
            "portfolio_obstructed": q4_obstructed and sector_obstructed,
            "q4": {
                "check_colors": joint_rows.tolist(),
                "site_colors": joint_sites.tolist(),
                "hx_witness_checks": joint_hx,
                "hz_witness_checks": joint_hz,
            },
            "sector_hx": {
                "check_colors": hx_rows.tolist(),
                "site_colors": hx_sites.tolist(),
                "witness_checks": sector_hx,
            },
            "sector_hz": {
                "check_colors": hz_rows.tolist(),
                "site_colors": hz_sites.tolist(),
                "witness_checks": sector_hz,
            },
        }


def certify(code, s_full):
    """Return an independently checkable symmetry certificate and its scope flags."""
    return CSSSymmetry(code).certify(s_full)


def verify_certificate(code, s_full, certificate):
    """Check equitability and quotient inconsistency directly from the returned evidence."""
    s_full = binary_matrix(s_full, ndim=1)
    assert len(s_full) == len(code.hx) + len(code.hz)
    sx, sz = np.split(s_full, [len(code.hx)])
    joint, x_sector, z_sector = (certificate[k] for k in ("q4", "sector_hx", "sector_hz"))

    def check_partition(edges, syndrome, part):
        rows, sites = part["check_colors"], part["site_colors"]
        assert len(rows) == edges.shape[0] and len(sites) == edges.shape[1]

        def verify_side(matrix, old, other, initial):
            signatures = defaultdict(set)
            for i, row in enumerate(matrix):
                counts = Counter((int(row[j]), other[j]) for j in np.flatnonzero(row))
                signatures[old[i]].add((initial[i], tuple(sorted(counts.items()))))
            assert all(len(group) == 1 for group in signatures.values())

        verify_side(edges, rows, sites, syndrome)
        verify_side(edges.T, sites, rows, [0] * len(sites))

    def verify_quotient(checks, syndrome, colors, indices):
        # Use the constituent column sums independently of the generator's
        # packed elimination. Also verify feasibility when there is no witness.
        from adversarial_errors.algebra import gf2_rank

        quotient = np.column_stack([
            checks[:, np.asarray(colors) == color].sum(axis=1) % 2 for color in sorted(set(colors))
        ])
        if indices is None:
            assert gf2_rank(quotient) == gf2_rank(np.column_stack((quotient, syndrome)))
            return False
        assert indices == sorted(set(indices)) and all(0 <= j < len(checks) for j in indices)
        assert not (quotient[indices].sum(axis=0) % 2).any()
        assert syndrome[indices].sum() % 2 == 1
        return True

    check_partition(code.pauli_checks, s_full, joint)
    check_partition(code.hx, sx, x_sector)
    check_partition(code.hz, sz, z_sector)
    qx = verify_quotient(code.hx, sx, joint["site_colors"], joint["hx_witness_checks"])
    qz = verify_quotient(code.hz, sz, joint["site_colors"], joint["hz_witness_checks"])
    bx = verify_quotient(code.hx, sx, x_sector["site_colors"], x_sector["witness_checks"])
    bz = verify_quotient(code.hz, sz, z_sector["site_colors"], z_sector["witness_checks"])
    assert certificate["q4_obstructed"] == (qx or qz)
    assert certificate["sector_obstructed"] == (bx or bz)
    assert certificate["portfolio_obstructed"] == ((qx or qz) and (bx or bz))


def _panel():
    """Deliberately chosen physical witnesses on unrestricted CSS code matrices."""
    from adversarial_errors.codes import bb_code, color_code, four_dimensional_toric_code, surface_code
    from adversarial_errors.models import CSSCode

    bell_checks = np.repeat(np.eye(3, dtype=np.uint8), 2, axis=1)
    bell = CSSCode("bell3", bell_checks, bell_checks)
    toric3 = surface_code(3)
    return [
        ("bell3-single-X", bell, {0: 1}, (np.array([0, 1, 2]), np.array([1, 0, 2, 3, 4, 5]))),
        ("toric2-half-path", surface_code(2), {0: 2}, _toric_translation(2)),
        ("toric3-portfolio", toric3, {0: 1, 1: 1}, None),
        ("toric3-sector-only", toric3, {0: 1, 1: 3}, None),
        ("toric4-half-path", surface_code(4), {0: 2, 1: 2}, _toric_translation(4)),
        ("toric8-half-path", surface_code(8), {i: 2 for i in range(4)}, _toric_translation(8)),
        ("toric4d-L2-strip", four_dimensional_toric_code(2), {0: 2, 24: 2},
         (np.roll(np.arange(64), 32), np.roll(np.arange(96), 48))),
        ("BB72-paired-pattern", bb_code(72), {i: 1 for i in (0, 3, 6, 9)},
         (np.roll(np.arange(36), 18), _translate_halves(36, 18))),
        ("Gross-paired-pattern", bb_code(144), {i: 1 for i in (3, 6, 12, 15, 18, 24)},
         (np.roll(np.arange(72), 36), _translate_halves(72, 36))),
        ("color3-single-X-control", color_code(3), {0: 1}, None),
    ]


def _toric_translation(d):
    checks = np.roll(np.arange(d**2).reshape(d, d), d//2, axis=1).ravel()
    return checks, np.concatenate((checks, checks + d**2))


def _translate_halves(width, shift):
    return np.roll(np.arange(2*width).reshape(2, width), shift, axis=1).ravel()


def _outcome(code, error, syndrome, correction, sweeps):
    from adversarial_errors.algebra import pauli_syndrome
    from run_degeneracy_channel import logical_labels

    if correction is None:
        return {"outcome": "syndrome_invalid", "work": sweeps}
    assert np.array_equal(pauli_syndrome(code.pauli_checks, correction), syndrome)
    residual = np.bitwise_xor(correction, error)
    label = logical_labels(code, residual[None, :])[0]
    return {
        "outcome": "valid_wrong_logical" if label.any() else "valid_correct_logical",
        "work": sweeps,
        "exact_physical_match": not bool(residual.any()),
        "correction": correction.tolist(),
        "correction_weight": int(np.count_nonzero(correction)),
        "residual_logical_label": label.tolist(),
    }


def _split_cells(colors, candidate):
    assignment = defaultdict(set)
    for color, symbol in zip(colors, candidate, strict=True):
        assignment[int(color)].add(int(symbol))
    return sorted(color for color, symbols in assignment.items() if len(symbols) > 1)


def _baseline_outcome(code, error, syndrome, method, result, certificate):
    correction, sweeps = result
    outcome = _outcome(code, error, syndrome, correction, sweeps)
    if correction is not None:
        if method.startswith("bp4-"):
            outcome["nonconstant_bp4_colors"] = _split_cells(certificate["q4"]["site_colors"], correction)
            assert not certificate["q4_obstructed"] or outcome["nonconstant_bp4_colors"]
        else:
            outcome["nonconstant_hx_sector_colors"] = _split_cells(
                certificate["sector_hx"]["site_colors"], correction >> 1)
            outcome["nonconstant_hz_sector_colors"] = _split_cells(
                certificate["sector_hz"]["site_colors"], correction & 1)
            for sector in ("hx", "hz"):
                assert (certificate[f"sector_{sector}"]["witness_checks"] is None
                        or outcome[f"nonconstant_{sector}_sector_colors"])
    return outcome


def _float_trace(engine, syndrome, certificate):
    """Locate the first measurable split in native FP64 BP4 on the membrane."""
    colors = np.asarray(certificate["q4"]["site_colors"])
    cells = [colors == i for i in np.unique(colors)]
    traces = {}
    for method in ("bp4-spa", "bp4-spa-d.5"):
        graph = engine.graphs[method]
        terminal = graph.run(syndrome, max_iterations=200)
        state = graph.initial_v2c()
        records = {}
        for iteration in range(1, terminal.iterations + 1):
            step = graph.sweep(state, syndrome)
            state = step.v2c
            spread = max(float(np.ptp(step.beliefs[sites], axis=0).max()) for sites in cells)
            relative_spread = spread / max(1., float(np.abs(step.beliefs).max()))
            split = _split_cells(colors, step.candidate)
            row = {"sweep": iteration, "max_belief_llr_range_within_color": spread,
                   "scaled_belief_llr_range": relative_spread, "split_colors": split}
            if spread:
                records.setdefault("first_detectable_belief_split", row)
            if split:
                records.setdefault("first_hard_assignment_split", row)
            if step.converged:
                records["first_syndrome_valid"] = row
                assert iteration == terminal.iterations and np.array_equal(step.candidate, terminal.candidate)
        assert terminal.converged == ("first_syndrome_valid" in records)
        assert np.array_equal(step.candidate, terminal.candidate)
        traces[method] = records
    return traces


def _automorphism(code, error, syndrome, permutation):
    from adversarial_errors.algebra import pauli_syndrome
    from run_degeneracy_channel import logical_labels

    rows, sites = permutation
    for matrix in (code.hx, code.hz):
        assert np.array_equal(matrix[np.ix_(rows, sites)], matrix)
    translated = error[sites]
    assert np.array_equal(pauli_syndrome(code.pauli_checks, translated), syndrome)
    assert not np.array_equal(error, translated)
    label = logical_labels(code, (error ^ translated)[None, :])[0]
    return {
        "hx_and_hz_row_permutation": rows.tolist(),
        "site_permutation": sites.tolist(),
        "translated_error": translated.tolist(),
        "same_logical_class": not bool(label.any()),
        "residual_logical_label": label.tolist(),
    }


def _exact_map_class(code, fiber, weights, p, reference_class_posterior):
    from run_degeneracy_channel import key_from_bits, logical_labels

    labels = [key_from_bits(row) for row in logical_labels(code, fiber)]
    classes, inverse = np.unique(labels, return_inverse=True)
    # At integral-percent total p, write site masses over denominator 300.
    # Integer numerators resolve logical-class mass ties exactly.
    p_num = int(round(100*p))
    assert p == p_num/100
    symbol_weights = [p_num**w * (300-3*p_num)**(code.n-w) for w in range(code.n + 1)]
    mass = []
    for i in range(len(classes)):
        histogram = np.bincount(weights[inverse == i], minlength=code.n+1)
        assert int(histogram.sum()) == 1 << (code.rank_x + code.rank_z)
        mass.append(sum(int(count)*value for count, value in zip(histogram, symbol_weights, strict=True)))
    largest = max(mass)
    total = sum(mass)
    for key, value in zip(classes, mass, strict=True):
        assert np.isclose(reference_class_posterior[key], value/total, rtol=1e-12)
    tied = [i for i in range(len(classes)) if mass[i] == largest]
    select = inverse == tied[0]
    members = fiber[select]
    posterior = np.array([symbol_weights[w]/largest for w in weights[select]])
    marginals = np.einsum("w,wva->va", posterior, np.eye(4)[members])
    acceptance = float(marginals[np.arange(code.n), members].prod(axis=1).sum())
    return {
        "c_star": str(classes[tied[0]]),
        "pi_star": largest/total,
        "exactly_tied_map_class_labels": [str(classes[i]) for i in tied],
        "D_ind_class_exact": float(-np.log2(acceptance)),
        "exact_map_class_product_acceptance_mass": acceptance,
        "class_map_tie_rule": "lexicographically first packed logical label among equal integer numerators",
    }


def _exact_panel(fixtures, rates):
    from cutoff_pauli import features
    from run_degeneracy_channel import syndromes

    summary = {}
    for name, code, sparse_error, _ in fixtures:
        if code.n > 8:
            continue
        error = np.zeros(code.n, dtype=np.uint8)
        for site, pauli in sparse_error.items():
            error[site] = pauli
        target = syndromes(code, error[None, :])[0]
        indices = np.arange(4**code.n)[:, None]
        words = ((indices >> (2*np.arange(code.n))) & 3).astype(np.uint8)
        observations = syndromes(code, words)
        reachable, inverse = np.unique(observations, axis=0, return_inverse=True)
        obstruction_keys = ("q4_obstructed", "sector_obstructed", "portfolio_obstructed")
        masks = {key: [] for key in obstruction_keys}
        engine = CSSSymmetry(code)
        for s in reachable:
            certificate = engine.certify(s)
            verify_certificate(code, s, certificate)
            for key in obstruction_keys:
                masks[key].append(certificate[key])
        all_weights = np.count_nonzero(words, axis=1)
        masses = []
        for p in rates:
            weights = (p/3)**all_weights * (1-p)**(code.n-all_weights)
            spectrum = np.bincount(inverse.ravel(), weights=weights, minlength=len(reachable))
            assert np.isclose(spectrum.sum(), 1., rtol=1e-12)
            masses.append({"physical_p": p,
                           **{key: float(spectrum[masks[key]].sum()) for key in obstruction_keys}})
            if name == "bell3-single-X":
                assert np.isclose(masses[-1]["portfolio_obstructed"],
                                  1 - ((1-p)**2 + 3*(p/3)**2)**3, rtol=1e-12)
        examples = {}
        for title, s in (("fixture", target), ("zero_syndrome_control", np.zeros_like(target))):
            fiber = words[np.all(observations == s, axis=1)]
            weights = np.count_nonzero(fiber, axis=1)
            metrics = []
            for p in rates:
                f = features(code, fiber, p)
                row = {
                    "physical_p": p,
                    "exact_syndrome_probability": float(np.sum((p/3)**weights * (1-p)**(code.n-weights))),
                    "mixture_of_class_product_acceptances_deficit_bits": f["D"],
                    "mixture_of_class_product_acceptances": float(2**(-f["D"])),
                    "exact_site_product_syndrome_mass": f["bit_random_valid"],
                    "D_ind_syndrome_exact": float(-np.log2(f["bit_random_valid"])),
                    "exact_site_product_logical_self_hit_mass": f["bit_random_success"],
                    "exact_site_map_syndrome_valid": bool(f["bit_map_valid"]),
                    "sitewise_uniform_argmax_ties_syndrome_mass": f["bit_tie_valid"],
                    "min_physical_weight": int(f["min_weight"]),
                    "logical_class_posterior": f["pi"],
                    **_exact_map_class(code, fiber, weights, p, f["pi"]),
                }
                if name == "bell3-single-X" and title == "fixture":
                    # One nonzero Bell parity. Two one-error and two
                    # two-error words, multiplied by two trivial Bell fibers.
                    a, b = 1-p, p/3
                    nonzero = 2*a*b + 2*b*b
                    zero = a*a + 3*b*b
                    assert np.isclose(row["exact_syndrome_probability"], nonzero*zero**2, rtol=1e-12)
                    pair_nonzero = 2*(a*b/nonzero)**2 + 2*(b*b/nonzero)**2
                    pair_zero = (a*a/zero)**2 + 3*(b*b/zero)**2
                    assert np.isclose(row["exact_site_product_syndrome_mass"],
                                      pair_nonzero*pair_zero**2, rtol=1e-12)
                    assert np.isclose(row["exact_map_class_product_acceptance_mass"],
                                      row["exact_site_product_syndrome_mass"], rtol=1e-12)
                if name == "toric2-half-path" and title == "fixture":
                    assert len(row["exactly_tied_map_class_labels"]) == 2
                metrics.append(row)
            examples[title] = {"syndrome": s.tolist(), "fiber_size": len(fiber), "metrics": metrics}
        summary[name] = {
            "words_enumerated": len(words),
            "all_syndrome_counts": {"reachable_syndromes": len(reachable),
                                   **{key: sum(masks[key]) for key in obstruction_keys}},
            "unconditional_obstruction_mass": masses,
            "examples": examples,
        }
    return summary


def _write_json(path, data):
    import json

    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2, allow_nan=False) + "\n")
    temp.replace(path)


def main():
    import argparse
    from pathlib import Path

    from adversarial_errors.algebra import pauli_syndrome
    from depol_stress_bp import Baselines
    from depol_stress_rescue import Rescuers

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path("results/depol-stress/symmetry"))
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    fixtures = _panel()
    p = 0.06
    cases = []
    policy_settings = {}
    for i, (name, code, sparse_error, permutation) in enumerate(fixtures):
        error = np.zeros(code.n, dtype=np.uint8)
        for site, pauli in sparse_error.items():
            error[site] = pauli
        syndrome = pauli_syndrome(code.pauli_checks, error)
        certificate = certify(code, syndrome)
        verify_certificate(code, syndrome, certificate)
        weight = len(sparse_error)
        shot = 910000 + i
        baseline = {}
        for horizon in (50, 200):
            engine = Baselines(code, p, max_iter=horizon)
            policy_settings[str(horizon)] = engine.specs
            baseline[str(horizon)] = {method: _baseline_outcome(code, error, syndrome, method, result, certificate)
                                      for method, result in engine.run(syndrome).items()}
        rescue_results = Rescuers(code, p).run(syndrome, shot)
        assert len(rescue_results["PriorTilt"]) == len(rescue_results["Relay"]) == 4
        cases.append({
            "name": name,
            "code": code.validation_record(),
            "cohort": "deliberate physical witness on unrestricted depolarizing channel",
            "physical_p": p,
            "error": error.tolist(),
            "error_weight": weight,
            "syndrome_rows": np.flatnonzero(syndrome).tolist(),
            "syndrome": syndrome.tolist(),
            "syndrome_probability_lower_bound_from_witness": (p/3)**weight * (1-p)**(code.n-weight),
            "certificate": certificate,
            "syndrome_preserving_automorphism": (
                None if permutation is None else _automorphism(code, error, syndrome, permutation)
            ),
            "baseline": baseline,
            "fp64_bp4_trace": _float_trace(engine, syndrome, certificate) if name == "toric4d-L2-strip" else None,
            "rescue_shot_id": shot,
            "rescue_indexed_seed_addresses": [shot + 1000000*j for j in range(4)],
            "rescue": {method: [_outcome(code, error, syndrome, *result) for result in runs]
                       for method, runs in rescue_results.items()},
        })
        names = [method for method, outcome in baseline["50"].items()
                 if outcome["outcome"] != "syndrome_invalid"]
        print(name, certificate["portfolio_obstructed"], names, flush=True)
    _write_json(args.output / "witness-panel.json", {"policy_settings": policy_settings, "cases": cases})
    _write_json(args.output / "exact-small.json", _exact_panel(fixtures, (0.02, 0.06, 0.10)))


if __name__ == "__main__":
    main()
