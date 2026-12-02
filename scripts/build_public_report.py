"""Build a compact, source-linked static research report for GitHub Pages."""
from pathlib import Path
import csv
import json

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
PUBLIC = ROOT / "assets" / "research-data.js"


def read(path):
    with (RESULTS / path).open(newline="") as stream:
        return list(csv.DictReader(stream))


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


if __name__ == "__main__":
    main()
