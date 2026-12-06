"""fig1 (sheet locations), fig3 (Method A, 7 lakes), fig5 (height map on HMDA's line minus printed level).

    python paper/figs_1_3_5.py

Reads committed files only; writes paper/figures/. Never calls scripts/audit_hmda_sheets.py (it would rewrite gaps.png).
"""
import csv, json, sys
from pathlib import Path

import numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from shapely.geometry import LineString, Polygon, shape

ROOT = Path(__file__).resolve().parents[1]; sys.path.insert(0, str(ROOT))
from lakeaudit.geo import to_utm, utm_crs_for   # noqa: E402

REF = ROOT / "reference" / "hmda_ftl"; FIG = ROOT / "paper" / "figures"
FIX = {"4000": 6.0}                                    # Gurram: longitude printed 72°, shown at 78°
plt.rcParams.update({"font.size": 8, "axes.labelsize": 8, "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
                     "axes.linewidth": 0.6, "font.family": "DejaVu Sans"})
C_NAMED, C_RANDOM = "#d95f02", "#1b6ca8"
man = list(csv.DictReader((REF / "manifest.csv").open()))


def pts_of(m):
    rows = list(csv.DictReader((REF / "vertices" / f"{Path(m['file']).stem}.csv").open()))
    return [(float(r["lon"]) + FIX.get(m["hmda_id"], 0.0), float(r["lat"])) for r in rows]


def fig1():
    fig, ax = plt.subplots(figsize=(3.5, 3.9))
    cen = {}
    for m in man:
        p = Polygon(pts_of(m)); c = (p if p.is_valid else p.buffer(0)).centroid
        assert 17.0 < c.y < 18.2 and 78.0 < c.x < 79.0, (m["hmda_id"], c)
        cen[m["hmda_id"]] = c
        ax.scatter(c.x, c.y, s=26, marker="o" if m["register_status"] == "final" else "^",
                   facecolor=C_NAMED if m["group"] == "named" else C_RANDOM, edgecolor="black", linewidth=0.4, zorder=3)
    g = cen["4000"]
    ax.annotate("Gurram Cheruvu (4000):\nprinted at 72° E, shown +6°", (g.x, g.y), xytext=(78.75, 17.215),
                fontsize=6.5, arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3"), va="top", ha="right")
    ax.set_aspect(1 / np.cos(np.radians(17.45)))
    ax.set_xlabel("Longitude (° E)"); ax.set_ylabel("Latitude (° N)")
    ax.grid(lw=0.3, color="0.85"); ax.set_axisbelow(True)
    h = [Line2D([], [], ls="", marker="s", ms=6, mfc=C_NAMED, mec="black", mew=0.4, label="named (9, chosen)"),
         Line2D([], [], ls="", marker="s", ms=6, mfc=C_RANDOM, mec="black", mew=0.4, label="random (21, seeded)"),
         Line2D([], [], ls="", marker="o", ms=5, mfc="white", mec="black", mew=0.6, label="final notification"),
         Line2D([], [], ls="", marker="^", ms=5, mfc="white", mec="black", mew=0.6, label="preliminary only")]
    ax.plot(78.4738, 17.4239, marker="+", color="0.35", ms=7, mew=0.8, zorder=2)          # orientation only
    ax.text(78.4738, 17.4239 + 0.014, "Hussain Sagar", fontsize=6.3, color="0.35", ha="center", va="bottom")
    ax.legend(handles=h, loc="upper center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False, handletextpad=0.3,
              columnspacing=1.0)
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG / "fig1_locations.png", dpi=300)
    plt.close(fig)


def fig3():
    gaps = list(csv.DictReader((REF / "gaps.csv").open()))
    mi = {m["hmda_id"]: m for m in man}
    short = {"pedda_cheruvu_ramanthapur": "Pedda Cheruvu", "mir_alam_tank": "Mir Alam Tank", "gurram_cheruvu": "Gurram Cheruvu",
             "nalla_cheruvu_kukatpally": "Nalla Cheruvu", "durgam_cheruvu": "Durgam Cheruvu", "uppal_nalla_cheruvu": "Nalla Cheruvu",
             "ameenpur_cheruvu": "Pedda Cheruvu"}
    village = {"pedda_cheruvu_ramanthapur": "Ramanthapur", "mir_alam_tank": "Bahadurpura", "gurram_cheruvu": "Kandikal",
               "nalla_cheruvu_kukatpally": "Kukatpally", "durgam_cheruvu": "Raidurg", "uppal_nalla_cheruvu": "Uppal",
               "ameenpur_cheruvu": "Ameenpur"}
    fig, axs = plt.subplots(2, 4, figsize=(7.16, 4.0))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.05, wspace=0.06, hspace=0.22)
    for ax, r in zip(axs.flat, gaps):
        m = mi[r["hmda_id"]]
        pts = pts_of(m)
        f = next(f for f in json.loads((ROOT / "outputs" / r["lake_id"] / "boundary.geojson").read_text())["features"]
                 if f["properties"].get("layer") == "max_observed_extent")
        utm = utm_crs_for(*pts[0])
        ours = to_utm(shape(f["geometry"]), utm); line = to_utm(LineString(pts), utm)
        x0, y0 = line.centroid.x, line.centroid.y
        for p in ([ours] if ours.geom_type == "Polygon" else list(ours.geoms)):
            ax.fill(np.array(p.exterior.xy[0]) - x0, np.array(p.exterior.xy[1]) - y0, color="#4a90d9", alpha=0.65, lw=0)
            for h in p.interiors:
                ax.fill(np.array(h.xy[0]) - x0, np.array(h.xy[1]) - y0, color="white", lw=0)
        x, y = np.array(line.xy[0]) - x0, np.array(line.xy[1]) - y0
        ax.plot(x, y, color="black", lw=1.0)
        ax.plot([x[-1], x[0]], [y[-1], y[0]], color="black", lw=0.7, ls=(0, (1.5, 1.5)))
        ax.set_xticks([]); ax.set_yticks([])
        for s_ in ax.spines.values(): s_.set_linewidth(0.4); s_.set_color("0.6")
        # same box for every panel: fit the lake (plus a strip at the bottom for the scale bar) into the axes box
        pos = ax.get_position(); box = (pos.height * fig.get_figheight()) / (pos.width * fig.get_figwidth())
        bx0, by0, bx1, by1 = (line.union(ours.buffer(0))).bounds
        bx0 -= x0; bx1 -= x0; by0 -= y0; by1 -= y0
        w, h_ = (bx1 - bx0) * 1.08, (by1 - by0) * 1.22          # 4 % side margins, 16 % bottom strip + 6 % top
        if h_ / w > box: w = h_ / box
        else: h_ = w * box
        cx = (bx0 + bx1) / 2; top = by1 + 0.06 * (by1 - by0)
        ax.set_xlim(cx - w / 2, cx + w / 2); ax.set_ylim(top - h_, top); ax.set_aspect("equal", adjustable="box")
        L = next(v for v in (1000, 500, 200, 100, 50) if v <= 0.3 * w)
        sx, sy = cx - w / 2 + 0.05 * w, top - h_ + 0.05 * h_
        ax.plot([sx, sx + L], [sy, sy], color="black", lw=1.5, solid_capstyle="butt")
        ax.text(sx + L + 0.02 * w, sy, f"{L} m", ha="left", va="center", fontsize=6.5)
        ax.set_title(f"{short[r['lake_id']]}, {village[r['lake_id']]}" + ("*" if r["correction"] else ""), fontsize=7.5, pad=2)
        ax.text(0.5, -0.02, f"{float(r['ours_as_pct_of_sheet']):.0f}% of printed area · gap {float(r['gap_median_m']):.0f} m",
                transform=ax.transAxes, ha="center", va="top", fontsize=6.8)
    lg = axs.flat[-1]; lg.axis("off")
    h = [Line2D([], [], color="black", lw=1.0, label="HMDA sheet line\n(first reading)"),
         Line2D([], [], color="black", lw=0.7, ls=(0, (1.5, 1.5)), label="dam side: drawn,\nnot tabulated"),
         plt.Rectangle((0, 0), 1, 1, color="#4a90d9", alpha=0.65, lw=0,
                       label="max post-monsoon water\nextent seen by Sentinel-2\nsince 2019 (one witness,\nnot the FTL)")]
    lg.legend(handles=h, loc="upper left", bbox_to_anchor=(0.0, 1.0), frameon=False, fontsize=6.8, handlelength=1.8, labelspacing=0.9)
    lg.text(0.04, 0.0, "* longitude printed 72°, read as 78°\ngap = median distance from the\ntabulated shore to our edge",
            transform=lg.transAxes, fontsize=6.3, va="bottom", color="0.25")
    fig.savefig(FIG / "fig3_methodA.png", dpi=300)
    plt.close(fig)


def fig5():
    rows = list(csv.DictReader((ROOT / "research/level_contour/results_raw.csv").open()))
    v = np.array([float(r["height_on_hmda_line_minus_level_m"]) for r in rows])
    med, q1, q3 = np.median(v), *np.percentile(v, [25, 75])
    lo, hi = -4.5, 7.0
    fig, ax = plt.subplots(figsize=(3.5, 1.7))
    levels = []                                          # greedy stacking: no two dots closer than 0.24 m on one level
    placed = []
    for idx in np.argsort(v):
        x = max(v[idx], lo + 0.2)
        k = 0
        while any(abs(x - px) < 0.24 for px, pk in placed if pk == k): k += 1
        placed.append((x, k)); levels.append(k)
        ax.scatter(x, k, s=18, marker="<" if v[idx] < lo else "o", clip_on=False,
                   facecolor=C_NAMED if rows[idx]["group"] == "named" else C_RANDOM, edgecolor="black", linewidth=0.35, zorder=3)
    top = max(levels) + 1.6
    ax.axvspan(q1, q3, color="0.87", zorder=0, lw=0)
    ax.axvline(med, color="black", lw=0.9, zorder=1)
    ax.axvline(0, color="0.45", lw=0.6, ls="--", zorder=1)
    i = int(np.argmin(v))
    ax.annotate(f"{rows[i]['hmda_id']}\n\u2212{abs(v[i]):.1f} m\n(off scale)", (lo + 0.2, 0), xytext=(lo + 0.05, 2.1), fontsize=6.5,
                ha="left", va="center", arrowprops=dict(arrowstyle="-", lw=0.5, color="0.3", shrinkB=3))
    ax.text(q3 + 0.15, top - 0.35, f"median {med:+.2f} m\nmiddle half {q1:+.2f} to {q3:+.2f} m", fontsize=6.5, va="top")
    ax.set_xlim(lo, hi); ax.set_ylim(-0.8, top); ax.set_yticks([])
    for s_ in ("left", "right", "top"): ax.spines[s_].set_visible(False)
    ax.set_xlabel("Height map on HMDA's line − printed FTL level (m)")
    h = [Line2D([], [], ls="", marker="o", ms=4, mfc=C_NAMED, mec="black", mew=0.35, label="named"),
         Line2D([], [], ls="", marker="o", ms=4, mfc=C_RANDOM, mec="black", mew=0.35, label="random")]
    ax.legend(handles=h, loc="upper left", frameon=False, handletextpad=0.1, borderaxespad=0.1)
    fig.tight_layout(pad=0.2)
    fig.savefig(FIG / "fig5_heights.png", dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    fig1(); fig3(); fig5()
