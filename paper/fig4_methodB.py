"""fig4: Method B on two lakes. Same rules as research/level_contour/level_contour.py (window = HMDA's line + ~1 km,
seed = lowest height-map cell inside HMDA's line, 8-connected fill at or below the printed level, spilled = fill touches
the window edge). Height is shown relative to the sheet's printed level, so one colour scale serves both lakes.

    python paper/fig4_methodB.py
"""
import csv, os
from pathlib import Path
os.environ.setdefault("AWS_NO_SIGN_REQUEST", "YES"); os.environ.setdefault("GDAL_DISABLE_READDIR_ON_OPEN", "EMPTY_DIR")
import numpy as np, rasterio
from rasterio import features
from rasterio.windows import from_bounds
from scipy.ndimage import label
from shapely.geometry import Polygon
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

ROOT = Path(__file__).resolve().parents[1]; REF = ROOT / "reference" / "hmda_ftl"
DEM = "/vsicurl/https://copernicus-dem-30m.s3.amazonaws.com/Copernicus_DSM_COG_10_N17_00_E078_00_DEM/Copernicus_DSM_COG_10_N17_00_E078_00_DEM.tif"
PAD = 0.01
LAKES = [("3811", "not spilled"), ("1928", "spilled")]
man = {m["hmda_id"]: m for m in csv.DictReader((REF / "manifest.csv").open())}
inv = {r["hmda_id"]: r for r in csv.DictReader((REF / "inventory.csv").open())}
res = {r["hmda_id"]: r for r in csv.DictReader((ROOT / "research/level_contour/results_raw.csv").open())}

plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 6.5, "ytick.labelsize": 6.5, "legend.fontsize": 7,
                     "font.family": "DejaVu Sans"})
fig, axs = plt.subplots(1, 2, figsize=(7.16, 3.35))
norm = TwoSlopeNorm(vmin=-6, vcenter=0, vmax=20)
with rasterio.open(DEM) as src:
    for ax, (i, kind) in zip(axs, LAKES):
        m = man[i]
        rows = list(csv.DictReader((REF / "vertices" / f"{Path(m['file']).stem}.csv").open()))
        pts = [(float(r["lon"]), float(r["lat"])) for r in rows]
        sheet = Polygon(pts); sheet = sheet if sheet.is_valid else sheet.buffer(0)
        ftl = float(inv[i]["ftl_level_m"])
        x0, y0, x1, y1 = sheet.bounds
        w = from_bounds(x0 - PAD, y0 - PAD, x1 + PAD, y1 + PAD, src.transform)
        z = src.read(1, window=w).astype(float); T = src.window_transform(w)
        inside = features.rasterize([(sheet, 1)], z.shape, transform=T).astype(bool)
        seed = np.unravel_index(np.argmin(np.where(inside, z, np.inf)), z.shape)
        lab, _ = label(z <= ftl, structure=np.ones((3, 3)))
        reg = lab == lab[seed] if z[seed] <= ftl else np.zeros_like(inside)
        spilled = bool(reg[0].any() or reg[-1].any() or reg[:, 0].any() or reg[:, -1].any())
        assert spilled == (res[i]["spilled"] == "True"), i          # same answer as the committed results
        ext = (T.c, T.c + T.a * z.shape[1], T.f + T.e * z.shape[0], T.f)
        im = ax.imshow(z - ftl, extent=ext, cmap="RdBu_r", norm=norm, interpolation="nearest")
        ax.imshow(np.where(reg, 1.0, np.nan), extent=ext, cmap="Greys", vmin=0, vmax=1.4, alpha=0.55, interpolation="nearest")
        ax.contour(reg.astype(float), levels=[0.5], extent=(ext[0], ext[1], ext[3], ext[2]), origin="upper",
                   colors="black", linewidths=0.6)
        xs, ys = zip(*pts)
        ax.plot(list(xs) + [xs[0]], list(ys) + [ys[0]], color="#ffd23f", lw=1.6, solid_joinstyle="round")
        ax.plot(list(xs) + [xs[0]], list(ys) + [ys[0]], color="black", lw=0.5)
        ax.set_aspect(1 / np.cos(np.radians((y0 + y1) / 2)))
        ax.set_xlim(ext[0], ext[1]); ax.set_ylim(ext[2], ext[3])
        ax.xaxis.set_major_locator(plt.MaxNLocator(3)); ax.yaxis.set_major_locator(plt.MaxNLocator(4))
        ax.ticklabel_format(useOffset=False)
        ax.set_xlabel("Longitude (° E)")
        r = res[i]
        stat = (f"traced {float(r['area_ratio']):.2f}× printed area, IoU {float(r['iou']):.2f}" if not spilled
                else "fill reaches the window edge")
        ax.set_title(f"({'ab'[LAKES.index((i, kind))]}) {m['name'].replace('Ramanthapur ', '')} ({i}): {kind}\n"
                     f"level {ftl:.1f} m, bed {z[seed]:.1f} m; {stat}", fontsize=7, pad=3)
    axs[0].set_ylabel("Latitude (° N)")
fig.subplots_adjust(left=0.075, right=0.86, top=0.88, bottom=0.2, wspace=0.28)
cax = fig.add_axes([0.875, 0.25, 0.015, 0.58])
cb = fig.colorbar(im, cax=cax, orientation="vertical", extend="both", ticks=[-6, -3, 0, 5, 10, 15, 20])
cb.set_label("Height map − printed level (m)", fontsize=7); cb.ax.tick_params(labelsize=6.5)
h = [Line2D([], [], color="#ffd23f", lw=1.6, label="HMDA's FTL line (sheet)"),
     Patch(facecolor="0.55", alpha=0.55, edgecolor="black", lw=0.6, label="traced: connected cells at or below the printed level")]
fig.legend(handles=h, loc="lower center", ncol=2, frameon=False, bbox_to_anchor=(0.45, 0.0))
fig.savefig(ROOT / "paper/figures/fig4_methodB.png", dpi=300)
