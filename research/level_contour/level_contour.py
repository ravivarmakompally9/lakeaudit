"""Method B of the abstract (Objective 5): trace the sheet's printed full tank level on a public height map, and see
how close that comes to HMDA's line. HMDA's line is the answer key; nothing here changes or judges it.

Rules fixed before looking at any result (5 Dec 2026):
  height map   Copernicus GLO-30 (30 m, a surface model: it includes buildings and trees)
  lakes        every transcribed sheet whose printed level is a height above sea level (local "+100 m" style levels skipped)
  method       start at the lowest height-map cell inside HMDA's line; fill every connected cell at or below the printed level
               (8-neighbour); window = HMDA's line + 1 km; if the fill reaches the window edge it spilled -> counted as a failure
  compare      area vs the area printed on the sheet; along HMDA's tabulated shore (dam side excluded) the distance to our edge;
               and the height map's own height along HMDA's shore minus the printed level (how well the two agree)
  variant      the same, with the level shifted by the median height difference of the OTHER lakes (leave one out)
"""
import csv, json, os, sys
from pathlib import Path
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES"); os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np, rasterio, shapely
from rasterio.windows import from_bounds
from rasterio import features
from scipy.ndimage import label
from shapely.geometry import LineString, Polygon, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]; sys.path.insert(0, str(ROOT))
from lakeaudit.geo import to_utm, utm_crs_for, m2_to_acres, area_m2, to_wgs
REF = ROOT / "reference" / "hmda_ftl"; HERE = Path(__file__).resolve().parent
DEM = "/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N17_00_E078_00_DEM/Copernicus_DSM_COG_10_N17_00_E078_00_DEM.tif"
LOCAL_DATUM = {"4400", "4000", "4809", "1905"}          # printed level is relative (+100 m style), not above sea level
PAD = 0.01                                             # ~1 km


def run(level_shift: dict | None = None):
    inv = {r["hmda_id"]: r for r in csv.DictReader((REF / "inventory.csv").open())}
    out = []
    with rasterio.open(DEM) as src:
        for m in csv.DictReader((REF / "manifest.csv").open()):
            i = m["hmda_id"]
            if i in LOCAL_DATUM:
                continue
            rows = list(csv.DictReader((REF / "vertices" / f"{Path(m['file']).stem}.csv").open()))
            pts = [(float(r["lon"]), float(r["lat"])) for r in rows]
            sheet = Polygon(pts); sheet = sheet if sheet.is_valid else sheet.buffer(0)
            ftl = float(inv[i]["ftl_level_m"]) - (level_shift or {}).get(i, 0.0)
            x0, y0, x1, y1 = sheet.bounds
            w = from_bounds(x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD, src.transform)
            z = src.read(1, window=w).astype(float); T = src.window_transform(w)
            inside = features.rasterize([(sheet, 1)], z.shape, transform=T).astype(bool)
            seed = np.unravel_index(np.argmin(np.where(inside, z, np.inf)), z.shape)
            lab, _ = label(z <= ftl, structure=np.ones((3, 3)))
            reg = lab == lab[seed] if z[seed] <= ftl else np.zeros_like(inside)
            spilled = bool(reg[0].any() or reg[-1].any() or reg[:, 0].any() or reg[:, -1].any())
            utm = utm_crs_for(*pts[0])
            polys = [shape(g) for g, v in features.shapes(reg.astype("uint8"), mask=reg, transform=T)]
            ours = unary_union(polys) if polys else None
            shore = to_utm(LineString(pts), utm)
            smp = shapely.line_interpolate_point(shore, np.arange(0, shore.length, 5.0))
            ll = [to_wgs(p, utm) for p in smp]
            rc = [rasterio.transform.rowcol(T, p.x, p.y) for p in ll]
            zline = np.array([z[r, c] for r, c in rc if 0 <= r < z.shape[0] and 0 <= c < z.shape[1]])
            rec = {"hmda_id": i, "name": m["name"], "group": m["group"], "register_status": m["register_status"],
                   "printed_level_m": float(inv[i]["ftl_level_m"]), "level_used_m": round(ftl, 2),
                   "lake_bed_m": round(float(z[seed]), 1),
                   "height_on_hmda_line_minus_level_m": round(float(np.median(zline)) - float(inv[i]["ftl_level_m"]), 1),
                   "spilled": spilled, "printed_area_ac": float(inv[i]["ftl_area_ac"])}
            if ours is not None and not spilled:
                o, s = to_utm(ours, utm), to_utm(sheet, utm)
                d = shapely.distance(smp, o.boundary)
                rec.update(traced_area_ac=round(m2_to_acres(area_m2(ours)), 2),
                           area_ratio=round(m2_to_acres(area_m2(ours)) / float(inv[i]["ftl_area_ac"]), 2),
                           iou=round(o.intersection(s).area / o.union(s).area, 2),
                           gap_median_m=round(float(np.median(d)), 1), gap_p95_m=round(float(np.percentile(d, 95)), 1),
                           shore_within_30m_pct=round(100 * float((d <= 30).mean()), 1))
            out.append(rec)
    return out


if __name__ == "__main__":
    raw = run()
    bias = {r["hmda_id"]: r["height_on_hmda_line_minus_level_m"] for r in raw}
    loo = {i: float(np.median([b for j, b in bias.items() if j != i])) for i in bias}     # leave one out
    adj = run({i: -loo[i] for i in loo})
    for name, res in (("raw", raw), ("leave_one_out_shift", adj)):
        with (HERE / f"results_{name}.csv").open("w", newline="") as fh:
            keys = sorted({k for r in res for k in r}, key=lambda k: list(res[0]).index(k) if k in res[0] else 99)
            w = csv.DictWriter(fh, fieldnames=keys); w.writeheader(); w.writerows(res)
        ok = [r for r in res if "iou" in r]
        print(f"\n== {name}: {len(res)} lakes, {sum(r['spilled'] for r in res)} spilled, {len(res) - len(ok) - sum(r['spilled'] for r in res)} empty")
        for r in res:
            print(f"{r['hmda_id']:12s} {r['name'][:20]:20s} {r['group'][:3]} lvl {r['printed_level_m']:7.1f} bed {r['lake_bed_m']:6.1f} "
                  f"line-lvl {r['height_on_hmda_line_minus_level_m']:+6.1f}  " +
                  ("SPILLED" if r["spilled"] else ("empty" if "iou" not in r else
                   f"area {r['area_ratio']:4.2f}x  IoU {r['iou']:.2f}  gap med {r['gap_median_m']:5.0f} p95 {r['gap_p95_m']:5.0f}  within30 {r['shore_within_30m_pct']:3.0f}%")))
        if ok:
            print("median IoU %.2f | median gap %.0f m | lakes with IoU>=0.6: %d of %d" % (np.median([r['iou'] for r in ok]), np.median([r['gap_median_m'] for r in ok]), sum(r['iou'] >= .6 for r in ok), len(res)))
    print("\nheight map on HMDA's line minus printed level: median %+.1f m, middle half %+.1f to %+.1f m" % tuple(np.percentile(list(bias.values()), [50, 25, 75])))
