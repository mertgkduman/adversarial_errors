"""Build a compact, source-linked static research report for GitHub Pages."""
from pathlib import Path
import csv
import json
from collections import Counter

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PUBLIC = ROOT / "assets" / "research-data.js"
TANNER_PUBLIC = ROOT / "assets" / "tanner-data.js"


def read(path):
    with (RESULTS / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


def read_json(path):
    return json.loads((RESULTS / path).read_text())


def tanner_panels(cell, competition):
    """Extract full-parent-error trajectories and preserve their outcome labels."""
    competitors = {}
    if competition:
        for row in competition["syndromes"]:
            for support in row["absorbing_inputs"]:
                competitors[tuple(support)] = row["competitors"]
    panels = []
    for parent in cell["parents"]:
        support = parent["support"]
        trial = parent["inducing_errors"][-1]
        assert trial["support"] == support
        decoders = {}
        for name, outcome in trial["decoders"].items():
            trajectory = cell["trajectories"][outcome["trajectory"]]
            hard = trajectory["hard_decisions"]
            residual = trajectory["residual_checks"]
            assert len(hard) == len(residual)
            first = next((index + 1 for index, row in enumerate(residual) if not row), None)
            assert first == outcome["first_match"]
            decoders[name] = {
                "firstMatch": first,
                "firstValid": outcome["first_valid"],
                "final": outcome["final"],
                "period": outcome["tail_hard_period"],
                "localized": outcome["localized_never_match"],
                "critical": parent["localized_critical_number"][name],
                "correctionWeight": [len(row) for row in hard],
                "residualChecks": [len(row) for row in residual],
            }
        structure = parent["structure"]
        panel = {
            "family": parent["family"],
            "a": len(support),
            "b": len(structure["odd_checks"]),
            "support": support,
            "decoders": decoders,
        }
        if tuple(support) in competitors:
            panel["competitors"] = [
                {"support": row["support"], "logicalLabel": row["logical_label"]}
                for row in competitors[tuple(support)]
            ]
        panels.append(panel)
    return panels


def tanner_data():
    competition = read_json("tanner-sets/three-three.json")
    names = {
        "surface": "Toric d=3",
        "color": "Color d=3",
        "bb72": "BB [[72,12,6]]",
        "bb144": "Gross [[144,12,12]]",
    }
    codes = []
    for code, label in names.items():
        study = read_json(f"tanner-sets/{code}.json")
        sectors = {}
        for sector, cell in study["sectors"].items():
            catalogue = cell["catalogue"]
            counts = catalogue["connected_counts"]
            absorbing = Counter()
            for row in counts:
                if row["absorbing"]:
                    absorbing[row["a"], row["b"]] += row["count"]
            assert sum(absorbing.values()) == len(catalogue["absorbing_supports"])
            splits = catalogue["generator_splits"]
            source_competition = competition.get(code, {}).get(sector)
            if source_competition:
                assert source_competition["graph_hash"] == catalogue["graph_hash"]
                syndromes = source_competition["syndromes"]
                assert sum(len(row["absorbing_inputs"]) for row in syndromes) == source_competition["motifs"]
                candidate_counts = {len(row["competitors"]) for row in syndromes}
                class_counts = {row["distinct_logical_classes"] for row in syndromes}
                translation_counts = {len(row["syndrome_fixing_translations"]) for row in syndromes}
                assert len(candidate_counts) == len(class_counts) == len(translation_counts) == 1
                summary = {
                    "motifs": source_competition["motifs"],
                    "syndromes": len(syndromes),
                    "competitors": candidate_counts.pop(),
                    "classes": class_counts.pop(),
                    "translations": translation_counts.pop(),
                }
            else:
                summary = None
            sectors[sector] = {
                "connected": sum(row["count"] for row in counts),
                "fullyAbsorbing": sum(row["count"] for row in counts if row["fully_absorbing"]),
                "absorbing": [{"a": a, "b": b, "count": count}
                              for (a, b), count in sorted(absorbing.items())],
                "splits": {"total": len(splits),
                           "symmetric": sum(row["symmetric"] for row in splits),
                           "bothAbsorbing": sum(row["both_absorbing"] for row in splits)},
                "panels": tanner_panels(cell, source_competition),
                "competition": summary,
            }
        assert set(sectors) == {"x", "z"}
        codes.append({"id": code, "label": label, "settings": study["settings"], "sectors": sectors})

    fixture = read_json("tanner-sets/b1-fixture.json")
    codes.append({
        "id": "b1-fixture", "label": "B1 [[882,24]] fixture", "fixture": True,
        "settings": {"p_depolarizing": fixture["p"], "iterations": fixture["iterations"],
                     "tail": fixture["tail"]},
        "sectors": {"x": {"panels": tanner_panels(fixture, None)}},
    })

    stress = []
    archive = read_json("tanner-sets/stress-overlap.json")
    for cell in archive["cells"]:
        counts = cell["counts"]
        assert cell["draws"] == counts["draws"] and cell["hard"] == counts["hard"]
        for feature in ("contained_positive_absorbing", "component_positive_absorbing",
                        "contained_generator_half", "component_generator_half"):
            assert 0 <= counts[feature + "_hard"] <= counts[feature] <= cell["draws"]
            assert counts[feature + "_hard"] <= cell["hard"]
        stress.append({"code": "surface" if cell["code"] == "toric" else cell["code"],
                       "p": cell["p_percent"], "stream": cell["stream"],
                       "draws": cell["draws"], "hard": cell["hard"], "counts": counts})
    assert len(stress) == 20 and sum(cell["draws"] for cell in stress) == 44416
    return {"codes": codes, "stress": stress}


def main():
    cells = read("short-ms/cells.csv")
    cascades = read("short-ms/cascades.csv")
    settings = read("short-ms/settings.csv")
    by_code = {row["code"]: row for row in settings}
    data = []
    for cell in cells:
        if cell["cohort"] != "primary":
            continue
        code = cell["code"]
        rate = cell["p"]
        methods = [row for row in cascades if row["cohort"] == "primary"
                   and row["code"] == code and row["p"] == rate]
        assert len(methods) == 5
        record = dict(code=code, n=int(by_code[code]["n"]), k=int(by_code[code]["k"]),
                      distance=by_code[code]["distance"], p=int(rate), draws=int(cell["draws"]),
                      invalid=int(cell["invalid"]), wrong=int(cell["wrong"]),
                      correct=int(cell["correct"]), sweeps=float(cell["mean_baseline_sweeps"]),
                      cap=int(cell["cap"]), normalization=float(by_code[code]["normalization"]),
                      damping=float(by_code[code]["damping"]),
                      rescue={r["method"]: {"correct":int(r["new_correct"]), "wrong":int(r["new_wrong"]),
                                             "invalid":int(r["still_invalid"])} for r in methods})
        assert record["invalid"] + record["wrong"] + record["correct"] == record["draws"]
        for result in record["rescue"].values():
            assert sum(result.values()) == record["invalid"]
        data.append(record)
    assert len(data) == 36
    PUBLIC.write_text("window.RESEARCH_DATA = " + json.dumps(data, separators=(",", ":")) + ";\n")
    print(f"Wrote {len(data)} verified code-rate records to {PUBLIC.relative_to(ROOT)}")
    tanner = tanner_data()
    TANNER_PUBLIC.write_text("window.TANNER_DATA = " + json.dumps(tanner, separators=(",", ":")) + ";\n")
    print(f"Wrote {len(tanner['codes'])} Tanner studies and {len(tanner['stress'])} verified stress cells to {TANNER_PUBLIC.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
