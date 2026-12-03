"""The transcribed HMDA sheets stay what they are: every sheet has a table, values match what was printed,
and the stored decimal degrees are the printed degrees-minutes-seconds."""
import csv
import re
from pathlib import Path

REF = Path(__file__).resolve().parents[1] / "reference" / "hmda_ftl"
MAN = list(csv.DictReader((REF / "manifest.csv").open()))


def _table(m):
    return list(csv.DictReader((REF / "vertices" / f"{Path(m['file']).stem}.csv").open()))


def test_every_sheet_is_transcribed_in_order():
    assert len(MAN) == 30
    for m in MAN:
        rows = _table(m)
        assert len(rows) >= 4, m["hmda_id"]
        assert [int(r["n"]) for r in rows] == list(range(1, len(rows) + 1)), m["hmda_id"]


def test_decimal_degrees_are_the_printed_values():
    for m in MAN:
        rows = _table(m)
        for r in rows:
            for dec, dms in ((r["lat"], r["lat_printed"]), (r["lon"], r["lon_printed"])):
                d, mi, s = map(float, re.match(r"(\d+)°(\d+)'([\d.]+)\"", dms).groups())
                assert abs(float(dec) - (d + mi / 60 + s / 3600)) < 1e-6 and mi < 60 and s < 60, (m["hmda_id"], r["n"])
        for a, b in zip(rows, rows[1:]):        # the sheet prints the distance from the previous point
            assert a["dist_next_m"] == b["dist_from_previous_printed_m"], (m["hmda_id"], a["n"])


def test_gurram_is_stored_as_printed_not_as_corrected():
    g = next(m for m in MAN if m["hmda_id"] == "4000")
    assert all(r["lon_printed"].startswith("72°") for r in _table(g))


def test_nothing_from_the_pilot_counts_as_published():
    assert all(r["counts_toward_published_error_rate"] == "False" for r in csv.DictReader((REF / "gaps.csv").open()))
