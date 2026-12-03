"""Audit the transcribed HMDA sheets: (1) the three gates, on each sheet exactly as printed; (2) whether the
sheet agrees with itself; (3) for lakes with a run, the gap between the sheet's line and our max observed extent.

THE BUND. The vertex table runs along the shore and stops at each end of the dam. The dam itself is drawn as a
curve but has no coordinates. Closing the polygon with a straight line across it is our assumption, not HMDA's,
so on its own it must never make a sheet look wrong:
  * a sheet is `self_consistent` if its points are in the region, its printed sides match its coordinates, and its
    printed perimeter is within 2 % of (sides + straight closing line) OR of (sides + printed bund length);
  * gaps are measured along the tabulated shore only, never along the closing side;
  * the area enclosed by the points is reported but is not a test: it misses whatever lies behind the dam's curve.
The either/or perimeter rule was added after seeing this pilot (3 Dec 2026). Freeze it before the main sample.

    python scripts/audit_hmda_sheets.py

Reads reference/hmda_ftl/{manifest,inventory}.csv, vertices/*.csv and outputs/<lake>/; writes
reference/hmda_ftl/audit.csv, gaps.csv and gaps.png. It never writes under outputs/, so nothing here can
enter the published error rate. Every transcription is a FIRST reading until a second person signs it off.
"""
from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

import numpy as np
import shapely
from shapely import make_valid
from shapely.geometry import LineString, Polygon, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from lakeaudit.ftl_extract.gates import run_gates, vertices_from_rows   # noqa: E402
from lakeaudit.geo import area_m2, geodesic_m, m2_to_acres, to_utm, utm_crs_for   # noqa: E402

REF = ROOT / "reference" / "hmda_ftl"
PERIMETER_TOL = 0.02          # same as gate 3
STEP_M = 5.0
# Corrections are applied only to a separate, labelled copy. The gates always see the sheet as printed.
CORRECTIONS = {"4000": ("longitude 72° read as 78° on all 53 points", lambda lat, lon: (lat, lon + 6.0))}


def _f(x):
    return float(x) if x not in ("", "nil", None) else None


def _polygon(verts, fix=None):
    pts = [(v.lon, v.lat) for v in verts]
    if fix:
        pts = [fix(lat, lon)[::-1] for lon, lat in pts]
    p = Polygon(pts)
    if not p.is_valid:                     # area parts only; the gate has already recorded the failure
        g = make_valid(p)
        p = unary_union([q for q in getattr(g, "geoms", [g]) if q.geom_type in ("Polygon", "MultiPolygon")])
    return p


def main() -> None:
    man = list(csv.DictReader((REF / "manifest.csv").open()))
    inv = {r["hmda_id"]: r for r in csv.DictReader((REF / "inventory.csv").open())}
    audit, gaps, shapes = [], [], []
    for m in man:
        i, stem = inv[m["hmda_id"]], Path(m["file"]).stem
        rows = list(csv.DictReader((REF / "vertices" / f"{stem}.csv").open()))
        verts = vertices_from_rows(rows)
        perim, printed = _f(i["ftl_perimeter_m"]), _f(i["ftl_area_ac"])
        g = run_gates(verts, perim)
        corr = CORRECTIONS.get(m["hmda_id"])
        gc = None
        if corr:
            fixed = [{**r, **dict(zip(("lat", "lon"), corr[1](float(r["lat"]), float(r["lon"]))))} for r in rows]
            gc = run_gates(vertices_from_rows(fixed), perim)
        poly = _polygon(verts, corr[1] if corr else None)
        acres = m2_to_acres(area_m2(poly))
        sides = [_f(r["dist_from_previous_printed_m"]) for r in rows]
        seg = [r for r in g.reasons if r.startswith("segment")]
        n_out = sum(r.startswith("vertex") for r in g.reasons)
        shore_m = sum(geodesic_m(p.lat, p.lon, q.lat, q.lon) for p, q in zip(verts, verts[1:]))
        chord_m = geodesic_m(verts[-1].lat, verts[-1].lon, verts[0].lat, verts[0].lon)
        bund = _f(i["bund_m"])
        e_chord = (shore_m + chord_m - perim) / perim
        e_bund = None if bund is None else (shore_m + bund - perim) / perim
        perim_ok = min(abs(e) for e in (e_chord, e_bund) if e is not None) <= PERIMETER_TOL
        why = []
        if n_out:
            why.append(f"{n_out} points outside Telangana")
        if not g.gate2_closed:
            why.append("points do not form a simple polygon")
        if seg:
            why.append(f"{len(seg)} of {sum(x is not None for x in sides) - (sides[0] is not None)} printed sides disagree with the coordinates by more than 5 m")
        if not perim_ok:
            why.append(f"printed perimeter {perim:.0f} m vs {shore_m + chord_m:.0f} m (straight across the dam)"
                       + ("" if bund is None else f" or {shore_m + bund:.0f} m (sides + printed dam length)"))
        audit.append({
            "hmda_id": m["hmda_id"], "name": m["name"], "group": m["group"], "register_status": m["register_status"],
            "points": len(verts), "gate1": g.gate1_plausible, "gate2": g.gate2_closed, "gate3": g.gate3_consistent,
            "gates_passed_as_coded": g.passed, "perimeter_printed_m": perim,
            "perimeter_error_straight_pct": round(100 * e_chord, 1),
            "perimeter_error_with_bund_pct": None if e_bund is None else round(100 * e_bund, 1),
            "sides_failing": len(seg), "self_consistent": not why, "why_not": "; ".join(why),
            "area_printed_ac": printed, "area_from_points_ac_straight_dam": round(acres, 2),
            "correction": corr[0] if corr else "", "gates_passed_after_correction": gc.passed if gc else "",
            "reading": "first reading, not yet checked by a second person",
        })
        out = ROOT / "outputs" / m["lakeaudit_id"]
        if not (m["lakeaudit_id"] and (out / "run.json").exists()):
            continue
        run = json.loads((out / "run.json").read_text())
        if run["data_source"] == "sample":
            continue
        f = next(f for f in json.loads((out / "boundary.geojson").read_text())["features"]
                 if f["properties"].get("layer") == "max_observed_extent")
        ours = shape(f["geometry"])
        pts = [(v.lon, v.lat) for v in verts]
        if corr:
            pts = [corr[1](lat, lon)[::-1] for lon, lat in pts]
        utm = utm_crs_for(*pts[0])
        shore, o = to_utm(LineString(pts), utm), to_utm(ours, utm)
        smp = shapely.line_interpolate_point(shore, np.arange(0.0, shore.length, STEP_M))
        d = shapely.distance(smp, o.boundary)
        ours_ac = m2_to_acres(area_m2(ours))
        gaps.append({
            "lake_id": m["lakeaudit_id"], "hmda_id": m["hmda_id"], "register_status": m["register_status"], "match": m["match"],
            "sheet_ac_printed": printed, "ours_ac": round(ours_ac, 2), "ours_as_pct_of_sheet": round(100 * ours_ac / printed, 1),
            "shore_measured_m": round(shore.length), "gap_median_m": round(float(np.median(d)), 1),
            "gap_p95_m": round(float(np.percentile(d, 95)), 1), "gap_max_m": round(float(d.max()), 1),
            "shore_within_9m_pct": round(100 * float((d <= 9).mean()), 1), "shore_within_30m_pct": round(100 * float((d <= 30).mean()), 1),
            "shore_outside_our_water_pct": round(100 * float((~shapely.covers(o, smp)).mean()), 1),
            "sheet_self_consistent": not why, "correction": corr[0] if corr else "",
            "run_id": run["run_id"], "code_commit": run["code_commit"], "params_hash": run["params_hash"],
            "counts_toward_published_error_rate": False,
        })
        shapes.append((m, pts, ours, gaps[-1]))
    for name, rows in (("audit.csv", audit), ("gaps.csv", gaps)):
        with (REF / name).open("w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    for a in audit:
        print(f"{a['hmda_id']:12s} {a['name'][:22]:22s} {a['group']:6s} {a['register_status'][:5]} pts {a['points']:3d} "
              f"{'ok  ' if a['self_consistent'] else 'FLAG'} {a['why_not']}")
    for grp in ("random", "named"):
        s = [a for a in audit if a["group"] == grp]
        print(f"{grp}: {sum(not a['self_consistent'] for a in s)} of {len(s)} sheets flagged "
              f"({sum(not a['gates_passed_as_coded'] for a in s)} fail the gates as coded, which assume a straight dam)")
    print()
    for r in gaps:
        print(f"{r['lake_id']:27s} {r['register_status'][:5]} sheet {r['sheet_ac_printed']:6.1f} ac  ours {r['ours_ac']:6.1f} = {r['ours_as_pct_of_sheet']:4.0f}%  "
              f"gap med {r['gap_median_m']:5.0f}  p95 {r['gap_p95_m']:5.0f}  max {r['gap_max_m']:5.0f}  within 30 m {r['shore_within_30m_pct']:4.0f}%  outside our water {r['shore_outside_our_water_pct']:4.0f}%")
    figure(shapes)


def figure(shapes) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axs = plt.subplots(2, 4, figsize=(16, 9), dpi=110)
    polys = lambda g: [g] if g.geom_type == "Polygon" else list(g.geoms)
    for ax, (m, pts, ours, r) in zip(axs.flat, shapes):
        for p in polys(ours):
            ax.fill(*p.exterior.xy, color="#4a90d9", alpha=0.6, lw=0)
            for h in p.interiors:
                ax.fill(*h.xy, color="white", lw=0)
        x, y = zip(*pts)
        ax.plot(x, y, color="black", lw=1.6)
        ax.plot([x[-1], x[0]], [y[-1], y[0]], color="black", lw=0.8, ls=":")
        ax.set_aspect(1 / np.cos(np.radians(y[0])))
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{m['name']}, {m['village']} ({m['register_status']})\nour water = {r['ours_as_pct_of_sheet']:.0f} % of printed area · gap median {r['gap_median_m']:.0f} m"
                     + ("\nlongitude corrected 72°→78°" if r["correction"] else ""), fontsize=9.5)
    for ax in axs.flat[len(shapes):]:
        ax.axis("off")
    axs.flat[-1].text(0, 0.55, "Black: line on HMDA's published sheet\n(first reading, not yet double-checked)\nDotted: dam side, drawn but not tabulated\n\n"
                               "Blue: maximum post-monsoon water extent\nobserved by Sentinel-2, 2019–2025.\nOne witness, not the FTL.", fontsize=10, va="center")
    fig.tight_layout()
    fig.savefig(REF / "gaps.png")


if __name__ == "__main__":
    main()
