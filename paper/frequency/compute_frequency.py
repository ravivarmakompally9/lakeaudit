"""Annual surface-water frequency (Zou et al. 2017; Shukla et al. 2025) for the 30 HMDA FTL sheets.

For each pixel of a 20 m UTM grid and each calendar year:
    F = (# clear observations classified as water) / (# clear observations)
    water    : MNDWI = (B03 - B11)/(B03 + B11) > 0      (Xu 2006), fixed threshold, no Otsu
    clear    : SCL not in {0,1,3,8,9,10}, both bands finite and non-zero, B03 + B11 > 0
    MWb  F >= 0.25 | YLWb F >= 0.75 | SWb 0.25 <= F < 0.75 | AAWb = sum_{F>=0.25} F * pixel area
A lake-year whose median number of clear observations inside the HMDA polygon is < 12 is
"low confidence" (base-paper rule).

Imagery: Sentinel-2 L2A COGs, earth-search v1 (sentinel-2-l2a), every item with eo:cloud_cover < 60
in the calendar year. Each acquisition date is counted ONCE per pixel: the same pass appears in the
zone-43 and zone-44 tiles and, for 2019, as both the original (02.xx) and reprocessed (05.00) product.
Per lake and date we read one item whose footprint contains the window (highest baseline first);
only when none does are that date's items mosaicked (first clear pixel wins).
BOA offset: earth-search COGs are already offset-corrected (earthsearch:boa_offset_applied=true) while
raster:bands still says offset -0.1. The offset is applied only if baseline >= 04.00 AND the item says
boa_offset_applied=false (never observed here). Pre-04.00 data carry no offset.

Run:  PYTHONDONTWRITEBYTECODE=1 python paper/frequency/compute_frequency.py [--years 2025 2019]
Writes only inside paper/frequency/: cache/*.npz, frequency.csv, summary.json, run_log.json.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path

os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES")
os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
os.environ.setdefault("GDAL_HTTP_MULTIPLEX", "YES")
os.environ.setdefault("GDAL_HTTP_MAX_RETRY", "3")
os.environ.setdefault("GDAL_HTTP_RETRY_DELAY", "1")
os.environ.setdefault("CPL_VSIL_CURL_ALLOWED_EXTENSIONS", ".tif")
os.environ.setdefault("VSI_CACHE", "TRUE")

import numpy as np
import pandas as pd
import rasterio
from rasterio import features
from rasterio.enums import Resampling
from rasterio.transform import from_origin
from rasterio.vrt import WarpedVRT
from shapely.geometry import LineString, Point, Polygon, box, shape
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from lakeaudit.geo import to_utm, to_wgs, utm_crs_for  # noqa: E402
from lakeaudit.imagery import Grid  # noqa: E402

OUT = Path(__file__).resolve().parent
CACHE = OUT / "cache"
REF = ROOT / "reference" / "hmda_ftl"
STAC = "https://earth-search.aws.element84.com/v1"
COLL = "sentinel-2-l2a"
RES = 20.0
PAD_M = 300.0
MAX_CC = 60
BAD_SCL = [0, 1, 3, 8, 9, 10]
MIN_CLEAR = 12
AC = 4046.8564224
PX_AREA = RES * RES
SHORE_STEP_M = 5.0
NEAR_M = 30.0
THREADS = 24


# ------------------------------------------------------------------ lakes

def load_lakes() -> list[dict]:
    man = pd.read_csv(REF / "manifest.csv", dtype=str)
    inv = pd.read_csv(REF / "inventory.csv", dtype=str).set_index("hmda_id")
    lakes = []
    for _, r in man.iterrows():
        stem = Path(r["file"]).stem
        v = pd.read_csv(REF / "vertices" / f"{stem}.csv")
        lon = v["lon"].astype(float).to_numpy()
        lat = v["lat"].astype(float).to_numpy()
        if r["hmda_id"] == "4000":
            lon = lon + 6.0  # sheet prints 72 deg for 78 deg on every point
        coords = list(zip(lon, lat))
        utm = utm_crs_for(float(lon.mean()), float(lat.mean()))
        shore_wgs = LineString(coords)                 # tabulated shore, open
        poly_wgs = Polygon(coords)                     # closes across the dam side
        if not poly_wgs.is_valid:
            poly_wgs = poly_wgs.buffer(0)
        poly_utm = to_utm(poly_wgs, utm)
        shore_utm = to_utm(shore_wgs, utm)
        minx, miny, maxx, maxy = poly_utm.bounds
        x0 = np.floor((minx - PAD_M) / RES) * RES
        y1 = np.ceil((maxy + PAD_M) / RES) * RES
        x1 = np.ceil((maxx + PAD_M) / RES) * RES
        y0 = np.floor((miny - PAD_M) / RES) * RES
        grid = Grid(crs=utm, transform=from_origin(x0, y1, RES, RES),
                    width=int(round((x1 - x0) / RES)), height=int(round((y1 - y0) / RES)))
        win_wgs = to_wgs(box(x0, y0, x1, y1), utm)
        lakes.append(dict(
            hmda_id=r["hmda_id"], stem=stem, name=r["name"], group=r["group"],
            register_status=r["register_status"], village=r["village"],
            printed_ftl_ac=float(inv.loc[r["hmda_id"], "ftl_area_ac"]),
            n_vertices=len(coords), coords_wgs=coords, poly_utm=poly_utm, shore_utm=shore_utm,
            grid=grid, win_wgs=win_wgs, win_utm=box(x0, y0, x1, y1),
        ))
    return lakes


# ------------------------------------------------------------------ STAC

def search_year(year: int, bbox) -> list:
    from pystac_client import Client
    c = Client.open(STAC)
    items = list(c.search(collections=[COLL], bbox=list(bbox), datetime=f"{year}-01-01/{year}-12-31",
                          query={"eo:cloud_cover": {"lt": MAX_CC}}).items())
    return items


def baseline(it) -> float:
    try:
        return float(it.properties.get("s2:processing_baseline") or 0)
    except ValueError:
        return 0.0


def plan_reads(items, lakes):
    """-> {item_id: [lake_idx,...]}, {(lake_idx, date): [item_id,...]} (mosaic order)."""
    by_date = defaultdict(list)
    for it in items:
        by_date[str(it.datetime.date())].append(it)
    item_lakes = defaultdict(list)
    lake_date_items = {}
    for li, lk in enumerate(lakes):
        for d, its in by_date.items():
            cand = []
            for it in its:
                g = shape(it.geometry)
                if not g.intersects(lk["win_wgs"]):
                    continue
                contains = g.contains(lk["win_wgs"])
                same_zone = str(it.properties.get("proj:epsg") or it.properties.get("proj:code", "")).endswith(str(lk["grid"].crs.to_epsg()))
                cand.append((-baseline(it), not contains, not same_zone,
                             it.properties.get("eo:cloud_cover", 100), it.id, it, contains))
            if not cand:
                continue
            cand.sort(key=lambda c: c[:5])
            if cand[0][6]:
                chosen = [cand[0][5]]
            else:  # no single footprint covers the window: mosaic the top-baseline group
                top = cand[0][0]
                chosen = [c[5] for c in cand if c[0] == top]
            lake_date_items[(li, d)] = [c.id for c in chosen]
            for c in chosen:
                item_lakes[c.id].append(li)
    return item_lakes, lake_date_items


def _warp(src, grid: Grid, resampling):
    with WarpedVRT(src, crs=grid.crs, transform=grid.transform, width=grid.width, height=grid.height,
                   resampling=resampling, src_nodata=0, nodata=0) as vrt:
        return vrt.read(1)


def scale_band(arr, asset, it):
    rb = (asset.extra_fields or {}).get("raster:bands") or [{}]
    sc = rb[0].get("scale", 0.0001)
    off = rb[0].get("offset", 0.0) or 0.0
    out = arr.astype("float32") * sc
    applied = False
    if off and baseline(it) >= 4.0 and it.properties.get("earthsearch:boa_offset_applied") is False:
        out = out + off
        applied = True
    out[arr == 0] = np.nan
    return out, applied


def read_item(it, lake_idx: list[int], lakes) -> dict:
    """Read SCL for every lake window; green+swir only where something is clear."""
    res = {}
    with rasterio.open(it.assets["scl"].href) as src:
        scls = {li: _warp(src, lakes[li]["grid"], Resampling.nearest) for li in lake_idx}
    need = [li for li in lake_idx if (~np.isin(scls[li], BAD_SCL)).any()]
    if not need:
        for li in lake_idx:
            res[li] = None
        return {"res": res, "offset_applied": False}
    with rasterio.open(it.assets["green"].href) as src:
        greens = {li: _warp(src, lakes[li]["grid"], Resampling.bilinear) for li in need}
    with rasterio.open(it.assets["swir16"].href) as src:
        swirs = {li: _warp(src, lakes[li]["grid"], Resampling.bilinear) for li in need}
    applied_any = False
    for li in lake_idx:
        if li not in need:
            res[li] = None
            continue
        g, a1 = scale_band(greens[li], it.assets["green"], it)
        s, a2 = scale_band(swirs[li], it.assets["swir16"], it)
        applied_any |= a1 or a2
        with np.errstate(divide="ignore", invalid="ignore"):
            m = (g - s) / (g + s)
        clear = (~np.isin(scls[li], BAD_SCL)) & np.isfinite(g) & np.isfinite(s) & ((g + s) > 0)
        water = clear & (m > 0)
        res[li] = (clear, water, m.astype("float32"))
    return {"res": res, "offset_applied": applied_any}


# ------------------------------------------------------------------ metrics

def mask_to_boundary(mask: np.ndarray, grid: Grid, win_utm):
    if not mask.any():
        return None
    shapes = [shape(g) for g, v in features.shapes(mask.astype("uint8"), mask=mask, transform=grid.transform) if v == 1]
    u = unary_union(shapes)
    b = u.boundary
    # the window frame is not a shoreline
    b = b.difference(win_utm.exterior.buffer(0.5 * RES))
    return None if b.is_empty else b


def shore_points(shore_utm):
    L = shore_utm.length
    d = np.append(np.arange(0.0, L, SHORE_STEP_M), L)
    return [shore_utm.interpolate(x) for x in d]


def metrics(lk, F, nclear):
    grid = lk["grid"]
    inside = features.rasterize([(lk["poly_utm"], 1)], out_shape=(grid.height, grid.width),
                                transform=grid.transform, fill=0, dtype="uint8").astype(bool)
    Fz = np.where(np.isfinite(F), F, 0.0)
    mwb = Fz >= 0.25
    ylwb = Fz >= 0.75
    swb = mwb & ~ylwb
    out = {}
    for suf, region in (("in", inside), ("win", np.ones_like(inside))):
        out[f"mwb_ac_{suf}"] = (mwb & region).sum() * PX_AREA / AC
        out[f"ylwb_ac_{suf}"] = (ylwb & region).sum() * PX_AREA / AC
        out[f"swb_ac_{suf}"] = (swb & region).sum() * PX_AREA / AC
        out[f"aawb_ac_{suf}"] = (Fz * (mwb & region)).sum() * PX_AREA / AC
    out["n_clear_obs"] = float(np.median(nclear[inside])) if inside.any() else float("nan")
    out["n_clear_obs_min_in"] = int(nclear[inside].min()) if inside.any() else 0
    out["polygon_px"] = int(inside.sum())
    b = mask_to_boundary(mwb, grid, lk["win_utm"])
    pts = shore_points(lk["shore_utm"])
    if b is None:
        out["gap_median_m"] = float("nan")
        out["gap_p90_m"] = float("nan")
        out["shore_within_30m_pct"] = 0.0
    else:
        d = np.array([b.distance(p) for p in pts])
        out["gap_median_m"] = float(np.median(d))
        out["gap_p90_m"] = float(np.percentile(d, 90))
        out["shore_within_30m_pct"] = float((d <= NEAR_M).mean() * 100)
    out["shore_len_m"] = lk["shore_utm"].length
    out["n_shore_pts"] = len(pts)
    return out


# ------------------------------------------------------------------ main

def run_year(year: int, lakes: list[dict], log: dict):
    t0 = time.time()
    xs = [c for lk in lakes for c in lk["win_wgs"].bounds]
    bbox = (min(xs[0::4]), min(xs[1::4]), max(xs[2::4]), max(xs[3::4]))
    items = search_year(year, bbox)
    idx = {it.id: it for it in items}
    item_lakes, lake_date_items = plan_reads(items, lakes)
    print(f"[{year}] {len(items)} items, {len(item_lakes)} to read, {len(lake_date_items)} lake-dates", flush=True)
    results = {}        # (item_id, li) -> (clear, water, mndwi) | None
    failed = defaultdict(list)   # li -> item ids
    offset_applied = 0
    with ThreadPoolExecutor(THREADS) as ex:
        futs = {ex.submit(read_item, idx[iid], lis, lakes): (iid, lis) for iid, lis in item_lakes.items()}
        for k, f in enumerate(as_completed(futs), 1):
            iid, lis = futs[f]
            try:
                r = f.result()
                offset_applied += int(r["offset_applied"])
                for li, v in r["res"].items():
                    results[(iid, li)] = v
            except Exception as e:  # skip, count
                for li in lis:
                    failed[li].append(f"{iid}: {type(e).__name__}: {str(e)[:120]}")
            if k % 25 == 0:
                print(f"  [{year}] {k}/{len(futs)} items read ({time.time() - t0:.0f} s)", flush=True)
    # combine: one observation per lake-date, first clear pixel wins
    per_lake = {}
    for li, lk in enumerate(lakes):
        g = lk["grid"]
        nclear = np.zeros((g.height, g.width), "int16")
        nwater = np.zeros((g.height, g.width), "int16")
        dates_used, dates_failed, dates_noclear = [], [], []
        for (lj, d), iids in sorted(lake_date_items.items(), key=lambda x: x[0][1]):
            if lj != li:
                continue
            got = [results.get((iid, li), "FAIL") for iid in iids]
            if all(x == "FAIL" for x in got):
                dates_failed.append(d)
                continue
            c_acc = np.zeros((g.height, g.width), bool)
            w_acc = np.zeros((g.height, g.width), bool)
            for x in got:
                if x is None or isinstance(x, str):
                    continue
                c, w, _ = x
                new = c & ~c_acc
                w_acc |= w & new
                c_acc |= new
            if c_acc.any():
                dates_used.append(d)
            else:
                dates_noclear.append(d)
            nclear += c_acc
            nwater += w_acc
        with np.errstate(divide="ignore", invalid="ignore"):
            F = np.where(nclear > 0, nwater / nclear, np.nan).astype("float32")
        np.savez_compressed(CACHE / f"{lk['stem']}_{year}.npz", F=F, nclear=nclear, nwater=nwater,
                            transform=np.array(g.transform)[:6], epsg=g.crs.to_epsg())
        per_lake[li] = dict(F=F, nclear=nclear, n_dates=len(dates_used) + len(dates_noclear),
                            n_dates_with_clear=len(dates_used), n_failed_dates=len(dates_failed),
                            failed_reads=failed.get(li, []))
    log[str(year)] = dict(n_items=len(items), n_items_read=len(item_lakes),
                          n_failed_items=len({f.split(':')[0] for v in failed.values() for f in v}),
                          offset_applied_items=offset_applied, seconds=round(time.time() - t0, 1),
                          baselines=dict(pd.Series([it.properties.get("s2:processing_baseline") for it in items]).value_counts()))
    print(f"[{year}] done in {time.time() - t0:.0f} s; failed items {log[str(year)]['n_failed_items']}", flush=True)
    return per_lake


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--years", nargs="+", type=int, default=[2025, 2019])
    ap.add_argument("--only", nargs="*", default=None, help="hmda_ids (debug)")
    a = ap.parse_args()
    lakes = load_lakes()
    if a.only:
        lakes = [lk for lk in lakes if lk["hmda_id"] in a.only]
    log = {"started_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "stac": STAC,
           "collection": COLL, "max_cloud_cover": MAX_CC, "bad_scl": BAD_SCL, "res_m": RES, "pad_m": PAD_M}
    rows = []
    for year in a.years:
        sel = [lk for lk in lakes if year == 2025 or lk["group"] == "named"]
        per = run_year(year, sel, log)
        for li, lk in enumerate(sel):
            p = per[li]
            m = metrics(lk, p["F"], p["nclear"])
            row = dict(hmda_id=lk["hmda_id"], name=lk["name"], village=lk["village"], group=lk["group"],
                       register_status=lk["register_status"], year=year,
                       n_clear_obs=m.pop("n_clear_obs"),
                       printed_ftl_ac=lk["printed_ftl_ac"])
            row["low_confidence"] = bool(not (row["n_clear_obs"] >= MIN_CLEAR))
            row.update({k: m[k] for k in ("mwb_ac_in", "ylwb_ac_in", "swb_ac_in", "aawb_ac_in",
                                          "mwb_ac_win", "ylwb_ac_win", "swb_ac_win", "aawb_ac_win")})
            row["mwb_pct_of_printed"] = 100 * m["mwb_ac_in"] / lk["printed_ftl_ac"]
            row["ylwb_pct_of_printed"] = 100 * m["ylwb_ac_in"] / lk["printed_ftl_ac"]
            row["gap_median_m"] = m["gap_median_m"]
            row["gap_p90_m"] = m["gap_p90_m"]
            row["shore_within_30m_pct"] = m["shore_within_30m_pct"]
            row.update(polygon_px=m["polygon_px"], polygon_ac=lk["poly_utm"].area / AC,
                       shore_len_m=m["shore_len_m"], n_dates=p["n_dates"],
                       n_dates_with_clear=p["n_dates_with_clear"], n_failed_dates=p["n_failed_dates"],
                       n_failed_reads=len(p["failed_reads"]))
            rows.append(row)
            if p["failed_reads"]:
                log.setdefault("failed_reads", {})[f"{lk['hmda_id']}_{year}"] = p["failed_reads"][:10]
    df = pd.DataFrame(rows)
    num = df.select_dtypes("float").columns
    df[num] = df[num].round(3)
    tag = "debug_" if a.only else ""
    df.to_csv((CACHE if a.only else OUT) / f"{tag}frequency.csv", index=False)
    log["finished_utc"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    ((CACHE if a.only else OUT) / f"{tag}run_log.json").write_text(json.dumps(log, indent=2, default=str))
    print(df[["hmda_id", "name", "year", "n_clear_obs", "printed_ftl_ac", "mwb_ac_in", "ylwb_ac_in",
              "mwb_pct_of_printed", "gap_median_m"]].to_string())


if __name__ == "__main__":
    main()
