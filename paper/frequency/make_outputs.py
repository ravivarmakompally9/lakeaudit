"""summary.json + figures from frequency.csv and cache/*.npz (no network).

Run: PYTHONDONTWRITEBYTECODE=1 python paper/frequency/make_outputs.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch, Rectangle
from rasterio.transform import Affine

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parents[1]))
from compute_frequency import load_lakes, CACHE  # noqa: E402

YL = "#2a78d6"    # year-long (categorical slot 1)
SW = "#1baf7a"    # seasonal  (slot 3)
Y19 = "#9a9893"   # 2019 (neutral)
Y25 = "#2a78d6"   # 2025
INK = "#0b0b0b"
INK2 = "#52514e"
LAND = "#e9e8e4"
NOOBS = "#ffffff"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 8, "axes.labelsize": 8,
                     "xtick.labelsize": 7, "ytick.labelsize": 7, "legend.fontsize": 7,
                     "axes.edgecolor": INK2, "axes.labelcolor": INK, "xtick.color": INK2,
                     "ytick.color": INK2, "savefig.dpi": 300})

SHORT = {"3811": "Ramanthapur Pedda Ch.", "4400": "Mir Alam Tank", "4000": "Gurram Cheruvu",
         "4809": "Nalla Ch. (Kukatpally)", "2735": "Oora Ch. (Kapra)", "2839": "Fox Sagar",
         "3706": "Durgam Cheruvu", "3804": "Nalla Ch. (Uppal)", "1200/34": "Pedda Ch. (Ameenpur)"}


def label(r):
    if r["hmda_id"] in SHORT:
        return SHORT[r["hmda_id"]]
    n = r["name"].split("(")[0].strip().title()
    return f"{n} ({r['hmda_id']})"


def rng(s):
    s = s.dropna()
    if s.empty:
        return None
    return {"median": round(float(s.median()), 1), "min": round(float(s.min()), 1),
            "max": round(float(s.max()), 1), "n": int(s.size)}


# ------------------------------------------------------------------ summary

def summary(df):
    d25 = df[df.year == 2025]
    out = {"method": "F = water/clear per pixel and calendar year; MWb F>=0.25, YLWb F>=0.75, SWb 0.25<=F<0.75, "
                     "AAWb = sum F*area over F>=0.25; MNDWI>0; clear = SCL not in {0,1,3,8,9,10}; 20 m grid; "
                     "low confidence = median clear obs inside HMDA polygon < 12. Areas clipped to the HMDA polygon "
                     "(pixel-centre rule) unless _win. Gap = distance from points every 5 m along HMDA's tabulated "
                     "shore (dam side excluded) to the nearest MWb edge in the window.",
           "year_2025": {}}
    for grp in ("random", "named"):
        g = d25[d25.group == grp]
        out["year_2025"][grp] = {
            "n_lakes": int(len(g)),
            "mwb_pct_of_printed": rng(g.mwb_pct_of_printed),
            "ylwb_pct_of_printed": rng(g.ylwb_pct_of_printed),
            "aawb_pct_of_printed": rng(100 * g.aawb_ac_in / g.printed_ftl_ac),
            "gap_median_m": rng(g.gap_median_m),
            "shore_within_30m_pct": rng(g.shore_within_30m_pct),
            "n_clear_obs": rng(g.n_clear_obs),
            "n_mwb_zero": int((g.mwb_ac_in == 0).sum()),
            "mwb_zero_lakes": g.loc[g.mwb_ac_in == 0, "hmda_id"].tolist(),
            "n_mwb_zero_in_window": int((g.mwb_ac_win == 0).sum()),
            "n_low_confidence": int(g.low_confidence.sum()),
            "low_confidence_lakes": g.loc[g.low_confidence, "hmda_id"].tolist(),
            "n_gap_undefined": int(g.gap_median_m.isna().sum()),
        }
    named = df[df.group == "named"]
    ch = []
    for hid, g in named.groupby("hmda_id", sort=False):
        a = g[g.year == 2019]
        b = g[g.year == 2025]
        if a.empty or b.empty:
            continue
        a, b = a.iloc[0], b.iloc[0]
        rec = {"hmda_id": hid, "name": b["name"], "village": b.get("village"), "printed_ftl_ac": b.printed_ftl_ac,
               "low_confidence_2019": bool(a.low_confidence), "low_confidence_2025": bool(b.low_confidence),
               "n_clear_obs_2019": a.n_clear_obs, "n_clear_obs_2025": b.n_clear_obs}
        for k in ("mwb", "ylwb", "swb", "aawb"):
            x, y = float(a[f"{k}_ac_in"]), float(b[f"{k}_ac_in"])
            rec[f"{k}_ac_2019"] = round(x, 2)
            rec[f"{k}_ac_2025"] = round(y, 2)
            rec[f"{k}_change_ac"] = round(y - x, 2)
            rec[f"{k}_change_pct"] = round(100 * (y - x) / x, 1) if x > 0 else None
        ch.append(rec)
    out["named_change_2019_2025"] = ch
    tot = pd.DataFrame(ch)
    if not tot.empty:
        out["named_change_totals"] = {k: {"ac_2019": round(tot[f"{k}_ac_2019"].sum(), 1),
                                          "ac_2025": round(tot[f"{k}_ac_2025"].sum(), 1),
                                          "change_pct": round(100 * (tot[f"{k}_ac_2025"].sum() / tot[f"{k}_ac_2019"].sum() - 1), 1)}
                                      for k in ("mwb", "ylwb", "swb", "aawb")}
    (HERE / "summary.json").write_text(json.dumps(out, indent=2, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    return out


# ------------------------------------------------------------------ fig a

def scalebar(ax, extent_m):
    x0, x1, y0, y1 = ax.get_xlim() + ax.get_ylim()
    w = x1 - x0
    for L in (2000, 1000, 500, 250, 200, 100):
        if L <= 0.3 * w:
            break
    bx = x0 + 0.06 * w
    by = y0 + 0.06 * (y1 - y0)
    ax.add_patch(Rectangle((bx, by), L, 0.012 * (y1 - y0), color=INK, lw=0, zorder=6))
    ax.text(bx + L / 2, by + 0.03 * (y1 - y0), f"{L:g} m" if L < 1000 else f"{L / 1000:g} km",
            ha="center", va="bottom", fontsize=6.5, color=INK, zorder=6,
            bbox=dict(fc="white", ec="none", alpha=0.7, pad=0.6))


def fig_maps(lakes, df):
    ids = ["3811", "4400", "4000", "4809", "3706", "3804", "1200/34"]
    lk_by = {lk["hmda_id"]: lk for lk in lakes}
    cmap = LinearSegmentedColormap.from_list("f", ["#cfe3f7", "#7fb2ea", "#2a78d6", "#14448a", "#0a2547"])
    cmap.set_bad(alpha=0)
    fig, axs = plt.subplots(2, 4, figsize=(7.16, 4.15))
    fig.subplots_adjust(left=0.01, right=0.99, top=0.99, bottom=0.01, wspace=0.04, hspace=0.04)
    letters = "abcdefg"
    for k, (ax, hid) in enumerate(zip(axs.flat, ids)):
        lk = lk_by[hid]
        d = np.load(CACHE / f"{lk['stem']}_2025.npz")
        F, n = d["F"], d["nclear"]
        T = Affine(*d["transform"])
        h, w = F.shape
        ext = (T.c, T.c + w * T.a, T.f + h * T.e, T.f)
        bg = np.where(n > 0, 1, 0)
        ax.imshow(bg, extent=ext, cmap=LinearSegmentedColormap.from_list("bg", [NOOBS, LAND]), vmin=0, vmax=1,
                  interpolation="nearest")
        Fm = np.ma.masked_where(~(np.nan_to_num(F) >= 0.25), F)
        ax.imshow(Fm, extent=ext, cmap=cmap, vmin=0.25, vmax=1, interpolation="nearest")
        xs, ys = lk["shore_utm"].xy
        ax.plot(xs, ys, color=INK, lw=0.9, zorder=5)
        ax.plot([xs[-1], xs[0]], [ys[-1], ys[0]], color=INK, lw=0.9, ls=(0, (1.2, 1.2)), zorder=5)
        # frame: polygon bounds + 150 m, square-ish to fill the panel
        minx, miny, maxx, maxy = lk["poly_utm"].bounds
        cx, cy = (minx + maxx) / 2, (miny + maxy) / 2
        half = max(maxx - minx, (maxy - miny) * 1.0) / 2 + 150
        halfy = half * 1.0
        ax.set_xlim(cx - half, cx + half)
        ax.set_ylim(cy - halfy, cy + halfy)
        ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(INK2); s.set_linewidth(0.5)
        r = df[(df.hmda_id == hid) & (df.year == 2025)].iloc[0]
        ax.text(0.03, 0.97, f"({letters[k]}) {SHORT[hid]}", transform=ax.transAxes, ha="left", va="top",
                fontsize=7, color=INK, bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.0), zorder=7)
        ax.text(0.97, 0.03, f"MWb {r.mwb_pct_of_printed:.0f}% · YLWb {r.ylwb_pct_of_printed:.0f}%\n"
                            f"of printed {r.printed_ftl_ac:.0f} ac · n={r.n_clear_obs:.0f}",
                transform=ax.transAxes, ha="right", va="bottom", fontsize=6, color=INK,
                bbox=dict(fc="white", ec="none", alpha=0.8, pad=1.0), zorder=7)
        scalebar(ax, None)
    # legend panel
    ax = axs.flat[7]
    ax.axis("off")
    cax = ax.inset_axes([0.12, 0.70, 0.76, 0.07])
    sm = plt.cm.ScalarMappable(cmap=cmap, norm=plt.Normalize(0.25, 1))
    cb = fig.colorbar(sm, cax=cax, orientation="horizontal", ticks=[0.25, 0.5, 0.75, 1.0])
    cb.outline.set_linewidth(0.4)
    cb.ax.tick_params(labelsize=6.5, length=2)
    cax.set_title("Water frequency F, 2025", fontsize=7, color=INK, pad=3)
    cax.axvline(0.75, color="white", lw=0.8)
    handles = [Line2D([], [], color=INK, lw=0.9, label="HMDA tabulated FTL line"),
               Line2D([], [], color=INK, lw=0.9, ls=(0, (1.2, 1.2)), label="closing side (dam, not tabulated)"),
               Patch(fc=LAND, ec=INK2, lw=0.3, label="F < 0.25 (clear, not water)"),
               Patch(fc=NOOBS, ec=INK2, lw=0.3, label="no clear observation")]
    ax.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, 0.02), frameon=False,
              fontsize=6.5, handlelength=2.2)
    ax.text(0.5, 0.50, "SWb: 0.25 ≤ F < 0.75   YLWb: F ≥ 0.75\nSentinel-2 MNDWI > 0, 20 m",
            transform=ax.transAxes, ha="center", va="center", fontsize=6.5, color=INK2)
    fig.savefig(HERE / "freq_maps.png", dpi=300)
    plt.close(fig)


# ------------------------------------------------------------------ fig b

def fig_bars(df):
    d = df[df.year == 2025].copy()
    d["swb_pct"] = 100 * d.swb_ac_in / d.printed_ftl_ac
    d = d.sort_values(["mwb_pct_of_printed", "ylwb_pct_of_printed"], ascending=False).reset_index(drop=True)
    fig, ax = plt.subplots(figsize=(7.16, 3.3))
    fig.subplots_adjust(left=0.075, right=0.995, top=0.97, bottom=0.42)
    x = np.arange(len(d))
    ax.bar(x, d.ylwb_pct_of_printed, width=0.72, color=YL, label="Year-long water (F ≥ 0.75)", zorder=3)
    ax.bar(x, d.swb_pct, bottom=d.ylwb_pct_of_printed, width=0.72, color=SW, edgecolor="white", linewidth=0.6,
           label="Seasonal water (0.25 ≤ F < 0.75)", zorder=3)
    ax.axhline(100, color=INK2, lw=0.7, ls=(0, (3, 2)), zorder=2)
    ax.text(len(d) - 0.5, 101.5, "printed FTL area", ha="right", va="bottom", fontsize=6.5, color=INK2)
    ax.set_xlim(-0.6, len(d) - 0.4)
    ymax = max(110, np.ceil((d.mwb_pct_of_printed.max() + 8) / 10) * 10)
    ax.set_ylim(0, ymax)
    ax.set_ylabel("Water area, % of printed FTL area\n(inside HMDA polygon, 2025)")
    labels = []
    for _, r in d.iterrows():
        s = label(r)
        if r.low_confidence:
            s += " †"
        labels.append(s)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=62, ha="right", rotation_mode="anchor", fontsize=6.3)
    for t, (_, r) in zip(ax.get_xticklabels(), d.iterrows()):
        if r.group == "named":
            t.set_fontweight("bold"); t.set_color(INK)
        else:
            t.set_color(INK2)
    for xi, (_, r) in zip(x, d.iterrows()):
        if r.group == "named":
            ax.plot(xi, -0.035 * ymax, marker="^", ms=3.5, color=INK, clip_on=False, zorder=4)
        if r.mwb_ac_in == 0:
            ax.text(xi, 1.5, "0", ha="center", va="bottom", fontsize=6, color=INK2)
    ax.grid(axis="y", color="#dddcd8", lw=0.5, zorder=0)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="x", length=0, pad=6)
    h, l = ax.get_legend_handles_labels()
    h.append(Line2D([], [], marker="^", ls="", color=INK, ms=4))
    l.append("named lake (bold); others: random sample")
    ax.legend(h, l, loc="upper right", frameon=False, ncol=1, bbox_to_anchor=(1.0, 0.93))
    fig.savefig(HERE / "freq_bars.png", dpi=300)
    plt.close(fig)


# ------------------------------------------------------------------ fig c

def fig_change(df):
    n = df[df.group == "named"]
    order = (n[n.year == 2025].sort_values("printed_ftl_ac", ascending=True).hmda_id.tolist())
    fig, axs = plt.subplots(1, 3, figsize=(7.16, 2.9), sharey=True)
    fig.subplots_adjust(left=0.165, right=0.99, top=0.88, bottom=0.15, wspace=0.08)
    y = np.arange(len(order))
    hgt = 0.38
    for ax, (k, ttl) in zip(axs, (("mwb", "MWb (F ≥ 0.25)"), ("ylwb", "YLWb (F ≥ 0.75)"),
                                  ("swb", "SWb (0.25 ≤ F < 0.75)"))):
        v19 = [float(n[(n.hmda_id == h) & (n.year == 2019)][f"{k}_ac_in"].iloc[0]) for h in order]
        v25 = [float(n[(n.hmda_id == h) & (n.year == 2025)][f"{k}_ac_in"].iloc[0]) for h in order]
        ax.barh(y + hgt / 2, v19, height=hgt, color=Y19, label="2019", zorder=3)
        ax.barh(y - hgt / 2, v25, height=hgt, color=Y25, label="2025", zorder=3)
        xm = max(max(v19), max(v25))
        for yi, a, b in zip(y, v19, v25):
            ax.text(a + xm * 0.015, yi + hgt / 2, f"{a:.0f}", va="center", fontsize=5.6, color=INK2)
            ax.text(b + xm * 0.015, yi - hgt / 2, f"{b:.0f}", va="center", fontsize=5.6, color=INK)
        ax.set_xlim(0, xm * 1.16)
        ax.set_xlabel(f"{ttl}, acres", fontsize=7)
        ax.grid(axis="x", color="#dddcd8", lw=0.5, zorder=0)
        for s in ("top", "right"):
            ax.spines[s].set_visible(False)
        ax.tick_params(axis="y", length=0)
    lab = []
    for h in order:
        r = n[(n.hmda_id == h) & (n.year == 2025)].iloc[0]
        lab.append(f"{SHORT[h]}\n(printed {r.printed_ftl_ac:.0f} ac)")
    axs[0].set_yticks(y)
    axs[0].set_yticklabels(lab, fontsize=6.2)
    axs[0].legend(loc="lower center", bbox_to_anchor=(1.6, 1.0), ncol=2, frameon=False)
    fig.savefig(HERE / "freq_change.png", dpi=300)
    plt.close(fig)


def main():
    df = pd.read_csv(HERE / "frequency.csv", dtype={"hmda_id": str})
    first = ["hmda_id", "name", "village", "group", "register_status", "year", "n_clear_obs", "low_confidence",
             "printed_ftl_ac", "mwb_ac_in", "ylwb_ac_in", "swb_ac_in", "aawb_ac_in", "mwb_ac_win", "ylwb_ac_win",
             "swb_ac_win", "aawb_ac_win", "mwb_pct_of_printed", "ylwb_pct_of_printed", "gap_median_m",
             "shore_within_30m_pct"]
    df = df[first + [c for c in df.columns if c not in first]]
    df.to_csv(HERE / "frequency.csv", index=False)
    lakes = load_lakes()
    s = summary(df)
    fig_maps(lakes, df)
    fig_bars(df)
    if (df.year == 2019).any():
        fig_change(df)
    print(json.dumps(s["year_2025"], indent=1))
    print(json.dumps(s.get("named_change_totals"), indent=1))


if __name__ == "__main__":
    main()
