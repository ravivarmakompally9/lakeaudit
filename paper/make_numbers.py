"""Every number the paper quotes, each with the file it came from. Writes paper/numbers.json.

    python paper/make_numbers.py

Reads only committed files (reference/, research/) plus paper/register_counts.json (portal re-fetch, 6 Dec 2026).
"""
import csv, json, re
from collections import Counter
from pathlib import Path

import numpy as np
from pyproj import Geod

ROOT = Path(__file__).resolve().parents[1]
REF = ROOT / "reference" / "hmda_ftl"
LC = ROOT / "research" / "level_contour"
G = Geod(ellps="WGS84")
rel = lambda p: str(Path(p).relative_to(ROOT))


def f(x):
    return float(x) if x not in ("", "nil", None) else None


def transcription():
    man = list(csv.DictReader((REF / "manifest.csv").open()))
    cats, per_sheet = Counter(), []
    all_d, ind = [], []
    for m in man:
        stem = Path(m["file"]).stem
        rows = list(csv.DictReader((REF / "vertices" / f"{stem}.csv").open()))
        for r in rows:
            rb = r["read_by"].strip()
            cats["look-alike digit settled by side length" if "look-alike" in rb else rb] += 1
        diffs = []
        for p, q in zip(rows, rows[1:]):
            pr = f(q["dist_from_previous_printed_m"])
            if pr is None:
                continue
            _, _, d = G.inv(float(p["lon"]), float(p["lat"]), float(q["lon"]), float(q["lat"]))
            diffs.append(abs(d - pr))
            if not any(("look-alike" in x["read_by"] or x["read_by"].strip() == "eye+distance") for x in (p, q)):
                ind.append(abs(d - pr))
        per_sheet.append({"hmda_id": m["hmda_id"], "group": m["group"], "points": len(rows), "printed_sides": len(diffs),
                          "within_0_35m": sum(x <= 0.35 for x in diffs), "within_5m": sum(x <= 5 for x in diffs),
                          "max_abs_diff_m": round(max(diffs), 2) if diffs else None})
        all_d += diffs
    with_sides = [s for s in per_sheet if s["printed_sides"]]
    changes = sum(len(re.findall(r"->", r["read_by"])) for m in man
                  for r in csv.DictReader((REF / "vertices" / f"{Path(m['file']).stem}.csv").open())
                  if "look-alike" in r["read_by"])
    n = len(all_d)
    return {
        "_source": "reference/hmda_ftl/vertices/*.csv (30 files), reference/hmda_ftl/manifest.csv; geodesic = pyproj Geod(ellps='WGS84').inv between consecutive points vs dist_from_previous_printed_m",
        "sheets": len(man),
        "total_points": sum(cats.values()),
        "points_by_read_by": dict(cats),
        "look_alike_digit_changes_written_out": changes,
        "note_read_by": "README says 25 look-alike settlements: the files hold 22 look-alike points carrying 25 written-out digit changes (3 points have 2), plus 3 points marked 'eye+distance' (sheets 3804, 700/EN/30). 796 + 332 + 22 + 3 = 1153.",
        "independent_check_note": "sides touching a look-alike or eye+distance point were partly settled by the printed side, so they agree by construction; the *_independent counts exclude them",
        "printed_sides_independent": len(ind), "sides_within_0_35m_independent": sum(x <= 0.35 for x in ind),
        "sides_within_5m_independent": sum(x <= 5 for x in ind),
        "sheets_with_printed_sides": len(with_sides),
        "sheets_without_sides": [s["hmda_id"] for s in per_sheet if not s["printed_sides"]],
        "printed_sides_checked": n,
        "sides_within_0_35m": sum(x <= 0.35 for x in all_d),
        "sides_within_0_35m_pct": round(100 * sum(x <= 0.35 for x in all_d) / n, 1),
        "sides_within_5m": sum(x <= 5 for x in all_d),
        "sides_within_5m_pct": round(100 * sum(x <= 5 for x in all_d) / n, 1),
        "sides_over_5m": sum(x > 5 for x in all_d),
        "sheets_with_any_side_over_5m": [s["hmda_id"] for s in with_sides if s["within_5m"] < s["printed_sides"]],
        "abs_diff_m_median": round(float(np.median(all_d)), 3),
        "abs_diff_m_p95": round(float(np.percentile(all_d, 95)), 3),
        "per_sheet": per_sheet,
    }


def audit():
    a = list(csv.DictReader((REF / "audit.csv").open()))
    flag = [r for r in a if r["self_consistent"] != "True"]
    by = lambda key: {k: {"sheets": sum(r[key] == k for r in a), "flagged": sum(r[key] == k for r in flag)}
                      for k in sorted({r[key] for r in a})}
    return {
        "_source": rel(REF / "audit.csv") + " (written by scripts/audit_hmda_sheets.py)",
        "rule": "flagged only if it fails with BOTH ways of closing the dam side (straight chord, printed bund length); perimeter tolerance 2 %; sides 5 m; rule written after seeing this pilot",
        "sheets": len(a), "flagged": len(flag),
        "by_group": by("group"), "by_register_status": by("register_status"),
        "random_group_fail_gates_as_coded_straight_dam": sum(r["group"] == "random" and r["gates_passed_as_coded"] != "True" for r in a),
        "named_group_fail_gates_as_coded_straight_dam": sum(r["group"] == "named" and r["gates_passed_as_coded"] != "True" for r in a),
        "flagged_sheets": [{"hmda_id": r["hmda_id"], "name": r["name"], "group": r["group"], "register_status": r["register_status"],
                            "reason": r["why_not"]} for r in flag],
        "reasons_count": dict(Counter(("points outside Telangana" if "outside" in r["why_not"] else
                                       "printed sides disagree with coordinates" if "printed sides disagree" in r["why_not"] else
                                       "printed perimeter disagrees under both dam closures") for r in flag)),
        "reading": "first reading, not yet checked by a second person",
    }


def method_a():
    g = list(csv.DictReader((REF / "gaps.csv").open()))
    man = {m["hmda_id"]: m for m in csv.DictReader((REF / "manifest.csv").open())}
    lakes = [{"lake_id": r["lake_id"], "hmda_id": r["hmda_id"], "name": man[r["hmda_id"]]["name"], "village": man[r["hmda_id"]]["village"],
              "register_status": r["register_status"], "match": r["match"],
              "sheet_ac_printed": float(r["sheet_ac_printed"]), "ours_ac": float(r["ours_ac"]),
              "ours_as_pct_of_sheet": float(r["ours_as_pct_of_sheet"]), "gap_median_m": float(r["gap_median_m"]),
              "gap_p95_m": float(r["gap_p95_m"]), "shore_within_30m_pct": float(r["shore_within_30m_pct"]),
              "shore_outside_our_water_pct": float(r["shore_outside_our_water_pct"]), "correction": r["correction"],
              "sheet_self_consistent": r["sheet_self_consistent"] == "True", "group": man[r["hmda_id"]]["group"]} for r in g]
    s = lambda k: {"median": round(float(np.median([l[k] for l in lakes])), 1),
                   "min": min(l[k] for l in lakes), "max": max(l[k] for l in lakes)}
    return {
        "_source": rel(REF / "gaps.csv") + " (written by scripts/audit_hmda_sheets.py); 'ours' = maximum post-monsoon water extent observed by Sentinel-2 since 2019, outputs/<lake>/boundary.geojson",
        "lakes": len(lakes), "per_lake": lakes,
        "ours_as_pct_of_sheet": s("ours_as_pct_of_sheet"), "gap_median_m": s("gap_median_m"),
        "gap_p95_m": s("gap_p95_m"), "shore_within_30m_pct": s("shore_within_30m_pct"),
        "caveats": "all 7 lakes are from the NAMED group (chosen by us), so they say nothing about rates; 4 of the 7 sheets are flagged in the self-consistency audit (4400, 4000, 4809, 3804); Ameenpur (1200/34) match to our lake is 'assumed'; Gurram (4000) longitude corrected 72->78 deg",
        "note": "gaps measured along HMDA's tabulated shore only (dam side has no coordinates); never counts toward a published error rate",
    }


def method_b():
    def load(name):
        rows = list(csv.DictReader((LC / name).open()))
        for r in rows:
            r["spilled"] = r["spilled"] == "True"
        ok = [r for r in rows if r.get("iou") not in (None, "")]
        empty = [r for r in rows if not r["spilled"] and r.get("iou") in (None, "")]
        return rows, ok, empty
    raw, ok, empty = load("results_raw.csv")
    adj, ok2, empty2 = load("results_leave_one_out_shift.csv")
    h = np.array([float(r["height_on_hmda_line_minus_level_m"]) for r in raw])
    h_wo = np.array([float(r["height_on_hmda_line_minus_level_m"]) for r in raw if r["hmda_id"] != "2500/10"])
    bed_depth = [float(r["printed_level_m"]) - float(r["lake_bed_m"]) for r in raw]
    return {
        "_source": rel(LC / "results_raw.csv") + ", " + rel(LC / "results_leave_one_out_shift.csv") + " (written by research/level_contour/level_contour.py, Copernicus GLO-30)",
        "lakes_tested": len(raw), "skipped_local_datum": 4,
        "raw": {"spilled": sum(r["spilled"] for r in raw), "empty": len(empty), "not_spilled_with_region": len(ok),
                "empty_lakes": [r["hmda_id"] for r in empty],
                "iou_not_spilled": {r["hmda_id"]: float(r["iou"]) for r in ok},
                "iou_not_spilled_median": round(float(np.median([float(r["iou"]) for r in ok])), 2),
                "area_ratio_not_spilled": {r["hmda_id"]: float(r["area_ratio"]) for r in ok}},
        "leave_one_out_shift": {"spilled": sum(r["spilled"] for r in adj), "empty": len(empty2),
                                "iou_not_spilled": {r["hmda_id"]: float(r["iou"]) for r in ok2}},
        "height_on_hmda_line_minus_level_m": {
            "median": round(float(np.median(h)), 2), "q25": round(float(np.percentile(h, 25)), 2), "q75": round(float(np.percentile(h, 75)), 2),
            "median_without_2500_10": round(float(np.median(h_wo)), 2),
            "q25_without_2500_10": round(float(np.percentile(h_wo, 25)), 2), "q75_without_2500_10": round(float(np.percentile(h_wo, 75)), 2),
            "min": float(h.min()), "max": float(h.max()), "outlier": {"hmda_id": "2500/10", "value_m": float(h.min())},
            "within_plus_minus_3m": int((np.abs(h) <= 3).sum()),
            "rounding_note": "per-lake values are rounded to 0.1 m; median of 26 = mean of two middle values (0.9, 1.0) = 0.95; quote as +0.9 m (README) or +1.0 m, IQR +0.3 to +1.4 m"},
        "printed_level_minus_lake_bed_m": {"min": round(min(bed_depth), 1), "max": round(max(bed_depth), 1),
                                            "median": round(float(np.median(bed_depth)), 1)},
    }


def cadastral():
    return {
        "_source": "research/cadastral_gudem/README.md (single lake: Gudem Cheruvu, HMDA 1928); fit re-run by paper/fig6_cadastral.py",
        "scope": "single lake",
        "scale_m_per_px": 0.343, "rotation_deg": 4.8, "blue_line_to_hmda_points_median_m": 3.8, "blue_line_to_hmda_points_p90_m": 14,
        "parcel_area_ratio_survey_11": [1.11, 1.13], "parcel_area_ratio_survey_13": [0.68, 0.71],
        "parcels_that_leaked": ["10", "14", "15"],
        "rerun_6_dec_2026": {"how": "page rendered 4000 px wide with pypdfium2, research/cadastral_gudem/geo.py run unchanged in a scratch folder",
                             "geo_py_printed": "scale m/px 0.343  rotation 4.77 deg  blue-line fit: median 3.8 m, 90% 14.0 m",
                             "fig6_recomputed": {"scale_m_per_px": 0.3427, "rotation_deg": 4.77, "median_m": 3.79, "p90_m": 14.05},
                             "reproduced": True, "parcel_ratios_rerun": False},
    }


def register():
    rc = json.loads((ROOT / "paper" / "register_counts.json").read_text())
    return {"_source": "https://lakes.hmda.gov.in/ re-fetched " + rc["fetched_utc"] + ", parsed with scripts/fetch_hmda_sheets.parse_register -> paper/register_counts.json",
            "register_rows": rc["rows"],
            "rows_note": "2,980 is a count of register rows; 27 HMDA ids appear on more than one row (not resolved: the portal was fetched once, and a repeated id may be a different lake in another village)", "final": rc["final"], "preliminary_only": rc["preliminary_only"],
            "hmda_ids_listed_more_than_once": rc["hmda_ids_appearing_more_than_once"], "rule": rc["rule"],
            "sample": {"sheets": 30, "named": 9, "random": 21, "random_final": 14, "random_preliminary": 7,
                       "_source": "reference/hmda_ftl/manifest.csv"}}


if __name__ == "__main__":
    out = {"generated_by": "paper/make_numbers.py",
           "register": register(), "transcription": transcription(), "sheet_self_consistency": audit(),
           "method_a_water_witness": method_a(), "method_b_level_on_height_map": method_b(), "cadastral_placement": cadastral()}
    (ROOT / "paper" / "numbers.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    t = out["transcription"]
    print({k: t[k] for k in t if k not in ("per_sheet",)})
    print(json.dumps({k: v for k, v in out["sheet_self_consistency"].items() if k != "flagged_sheets"}, indent=0))
    print(json.dumps(out["method_b_level_on_height_map"], indent=0))
