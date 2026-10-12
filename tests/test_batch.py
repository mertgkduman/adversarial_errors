import numpy as np

from adversarial_errors.algebra import pauli_syndrome
from adversarial_errors.batch import batched_binary_traces, batched_bp4_traces
from adversarial_errors.bp import BinaryBPConfig, run_binary_bp
from adversarial_errors.bp4 import BP4Config, run_bp4
from adversarial_errors.codes import surface_code
from adversarial_errors.pairs import make_adversarial_pair


def test_batched_binary_matches_single_decoder() -> None:
    code = surface_code(3)
    pairs = [
        make_adversarial_pair(code, sector="x", stabilizer_index=index, selection="exhaustive", selection_index=0)
        for index in (0, 1)
    ]
    syndromes = np.stack([pair.syndrome for pair in pairs])
    batched = batched_binary_traces(code.hz, syndromes, iterations=5)
    for index, syndrome in enumerate(syndromes):
        single = run_binary_bp(code.hz, syndrome, config=BinaryBPConfig(iterations=5))
        assert np.allclose(batched.trace[index], single.trace, rtol=0.0, atol=1e-12)
        expected_first = -1 if single.first_syndrome_match is None else single.first_syndrome_match
        assert batched.first_syndrome_match[index] == expected_first
        assert batched.final_syndrome_match[index] == single.final_snapshot.syndrome_match
        assert batched.clipped_events[index] == single.clipped_events


def test_batched_bp4_matches_single_decoder() -> None:
    code = surface_code(3)
    pairs = [
        make_adversarial_pair(code, sector="x", stabilizer_index=index, selection="exhaustive", selection_index=0)
        for index in (0, 1)
    ]
    syndromes = np.stack([pauli_syndrome(code.pauli_checks, pair.first) for pair in pairs])
    batched = batched_bp4_traces(code.pauli_checks, syndromes, iterations=5)
    for index, syndrome in enumerate(syndromes):
        single = run_bp4(code.pauli_checks, syndrome, config=BP4Config(iterations=5))
        assert np.allclose(batched.trace[index], single.trace, rtol=0.0, atol=1e-12)
        expected_first = -1 if single.first_syndrome_match is None else single.first_syndrome_match
        assert batched.first_syndrome_match[index] == expected_first
        assert batched.final_syndrome_match[index] == single.final_snapshot.syndrome_match
        assert batched.clipped_events[index] == single.clipped_events
