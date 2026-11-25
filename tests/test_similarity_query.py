import math
import sqlite3

from scripts.query_posterior_similarity import SCHEMA, identify_rate, query


def test_interval_queries_keep_certification_and_boundary_semantics():
    with sqlite3.connect(":memory:") as db:
        db.executescript(SCHEMA)
        db.executemany("INSERT INTO cell VALUES (?,?,?,?,?,?,?,?,?,?,?)", [
            ("dense", "code", "x_bsc", "bp", .05, 0., 0., 0., 3, 2, 0),
            ("dense", "code", "x_bsc", "bp", .05, 1., 1., 1., 4, 0, 1),
            ("dense", "code", "x_bsc", "bp", .05, 0., 2., .3, 5, 1, 1),
            ("dense", "code", "x_bsc", "bp", .06, 0., 0., 0., 7, 7, 0),
        ])
        selection = dict(code="code", channel="x_bsc", decoder="bp", population="dense", physical_p=.05)
        gap = query(db, **selection, axis="log_gap", low=0, high=1)
        assert gap["definitely_inside"]["shots"] == 3
        assert gap["unresolved_membership"]["shots"] == 5
        assert gap["candidate_estimate_inside"]["shots"] == 8
        assert gap["gap_identification_failure_rate"] == [2/6, 4/5]
        assert gap["gap_identification_fraction_of_failures"] == [2/5,4/5]
        closed = query(db, **selection, axis="log_gap", low=0, high=1, closed=True)
        assert closed["definitely_inside"]["shots"] == 7
        point = query(db, **selection, axis="similarity", low=math.exp(-1), high=math.exp(-1))
        assert point["exact_gap_inside"]["shots"] == 4
        ratio = query(db, **selection, axis="similarity", low=.8, high=1)
        assert ratio["definitely_inside"] == gap["definitely_inside"]
        assert ratio["distinct_exact_scores_inside"] == 1
        zero = query(db, **selection, axis="similarity", low=0, high=0)
        assert zero["possible_event_count"] == [0, 0]


def test_bounds_account_for_nonempty_selected_subset():
    assert identify_rate((0, 0, 0), (2, 0, 2)) == [1., 1.]
    assert identify_rate((0, 0, 0), (2, 0, 0)) == [0., 0.]
