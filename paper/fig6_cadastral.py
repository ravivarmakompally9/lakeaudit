"""fig6: HMDA's Gudem Cheruvu (1928) cadastral map placed on the ground, with HMDA's tabulated FTL points on top.

Steps (the scan is HMDA's public document, not stored in the repo):
  1. render the CADASTRAL PDF page at 4000 px wide to <work>/c0_full.png (pypdfium2)
  2. cd <work> && python research/cadastral_gudem/geo.py      -> <work>/tf.npy  (scale, rotation, tx, ty, epsg)
  3. python paper/fig6_cadastral.py <work>

Only the lake area of the map is shown: no legend, title block, signatures or survey list.
"""
import csv, sys
from pathlib import Path

import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.transforms import Affine2D
from PIL import Image
from pyproj import CRS, Transformer

ROOT = Path(__file__).resolve().parents[1]
work = Path(sys.argv[1])
s, th, tx, ty, epsg = np.load(work / "tf.npy")
Image.MAX_IMAGE_PIXELS = None
img = Image.open(work / "c0_full.png").convert("RGB")
W, H = img.size
cx0, cy0, cx1, cy1 = int(0.165 * W), int(0.165 * H), int(0.61 * W), int(0.80 * H)   # lake area only
crop = np.asarray(img.crop((cx0, cy0, cx1, cy1)))

rows = list(csv.DictReader((ROOT / "reference/hmda_ftl/vertices/1928.csv").open()))
t = Transformer.from_crs(4326, CRS.from_epsg(int(epsg)), always_xy=True)
E, N = np.array([t.transform(float(r["lon"]), float(r["lat"])) for r in rows]).T

# same blue-pixel rule and distance as geo.py, to print the fit quality from this run rather than copy it
import shapely
from scipy.spatial import cKDTree
from shapely.geometry import LineString
a = np.asarray(img).astype(int); r_, g_, b_ = a[..., 0], a[..., 1], a[..., 2]
blue = (b_ > 140) & (r_ < 90) & (g_ < 130) & (b_ - r_ > 80); blue[:, int(W * 0.72):] = False
ys, xs = np.nonzero(blue); P = np.c_[xs, ys].astype(float)[::3]
line = LineString(np.c_[E, N]); smp = np.array([(q.x, q.y) for q in shapely.line_interpolate_point(line, np.arange(0, line.length, 2.0))])
x_, y_ = P[:, 0] * s, -P[:, 1] * s
Q = np.c_[np.cos(th) * x_ - np.sin(th) * y_ + tx, np.sin(th) * x_ + np.cos(th) * y_ + ty]
d, _ = cKDTree(smp).query(Q); MED, P90 = np.median(d), np.percentile(d, 90)

plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "font.family": "DejaVu Sans"})
fig, ax = plt.subplots(figsize=(3.5, 4.0))
tr = Affine2D().scale(s, -s).rotate(th).translate(tx, ty) + ax.transData
ax.imshow(crop, extent=(cx0, cx1, cy1, cy0), transform=tr, interpolation="lanczos", zorder=0)
ax.plot(E, N, ls="", marker="o", ms=4.2, mfc="#ffd23f", mec="black", mew=0.6, zorder=3)
# corners of the transformed crop -> axis limits around the lake
c = np.array([[cx0, cy0], [cx1, cy0], [cx1, cy1], [cx0, cy1]], float)
def tf(p):
    x, y = p[:, 0] * s, -p[:, 1] * s
    return np.c_[np.cos(th) * x - np.sin(th) * y + tx, np.sin(th) * x + np.cos(th) * y + ty]
cc = tf(c)
e0, n0 = E.min() - 120, N.min() - 90
ax.set_xlim(max(cc[:, 0].min(), E.min() - 90), min(cc[:, 0].max(), E.max() + 150))
ax.set_ylim(max(cc[:, 1].min(), N.min() - 45), min(cc[:, 1].max(), N.max() + 45))
ax.set_aspect("equal")
ax.xaxis.set_major_locator(plt.MultipleLocator(100)); ax.yaxis.set_major_locator(plt.MultipleLocator(100))
ax.ticklabel_format(useOffset=False, style="plain")
ax.set_xlabel(f"Easting (m, UTM zone {int(epsg) - 32600}N)"); ax.set_ylabel("Northing (m)")
h = [plt.Line2D([], [], color="#1f5fbf", lw=2, label="FTL line as drawn on the cadastral map"),
     plt.Line2D([], [], ls="", marker="o", ms=4.2, mfc="#ffd23f", mec="black", mew=0.6,
                label="HMDA's tabulated FTL points (FTL sheet)")]
fig.subplots_adjust(left=0.2, right=0.98, top=0.99, bottom=0.25)
fig.legend(handles=h, loc="lower center", bbox_to_anchor=(0.55, 0.065), fontsize=6.8, frameon=False, handletextpad=0.4)
fig.text(0.55, 0.012, f"fit: {s:.3f} m per pixel, rotation {np.degrees(th):.1f}°\ndrawn line to HMDA's points: median {MED:.1f} m, 90 % within {P90:.0f} m",
         ha="center", fontsize=6.3, color="0.2")
fig.savefig(ROOT / "paper/figures/fig6_cadastral.png", dpi=300)
print("scale %.4f m/px  rotation %.2f deg  epsg %d  median %.2f m  p90 %.2f m" % (s, np.degrees(th), epsg, MED, P90))
