"""fig2: crops of HMDA FTL sheet 1306 (Pethala Kunta): drawing, coordinate table, lake-details box.
Officials' signatures, stamps and the title block's names are left out."""
from pathlib import Path
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pypdfium2 as pdfium

ROOT = Path(__file__).resolve().parents[1]
S = 4.0                                              # render scale; crop boxes are in PDF points (scale 1)
img = pdfium.PdfDocument(str(ROOT / "reference/hmda_ftl/sheets/1306.pdf"))[0].render(scale=S).to_pil().convert("L")
crop = lambda x0, y0, x1, y1: img.crop(tuple(int(v * S) for v in (x0, y0, x1, y1)))
drawing = crop(100, 140, 880, 600)
from PIL import ImageDraw                            # blank the table's corner; the table is shown in (b)
ImageDraw.Draw(drawing).rectangle([int((622 - 100) * S), int((550 - 140) * S), drawing.size[0], drawing.size[1]], fill=255)
table = crop(624, 552, 794, 684)
details = crop(899, 486, 1181, 582)

from PIL import ImageOps
table = ImageOps.expand(table, border=(int(16 * S), 0, 0, 0), fill=255)    # white margin on the left for the panel letter
details = ImageOps.expand(details, border=(int(16 * S), 0, 0, 0), fill=255)
plt.rcParams.update({"font.size": 8, "font.family": "DejaVu Sans"})
fig = plt.figure(figsize=(7.16, 2.6))
gs = fig.add_gridspec(2, 2, width_ratios=[1.79, 1], height_ratios=[0.708, 0.32], wspace=0.02, hspace=0.03,
                      left=0.005, right=0.995, top=0.995, bottom=0.005)
for spec, im, lab in ((gs[:, 0], drawing, "a"), (gs[0, 1], table, "b"), (gs[1, 1], details, "c")):
    ax = fig.add_subplot(spec); ax.imshow(im, cmap="gray", vmin=0, vmax=255, interpolation="lanczos")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values(): s.set_linewidth(0.5)
    ax.text(0.008, 0.985, lab, transform=ax.transAxes, ha="left", va="top", fontsize=9, fontweight="bold",
            bbox=dict(boxstyle="square,pad=0.15", fc="white", ec="none"))
fig.savefig(ROOT / "paper/figures/fig2_sheet_example.png", dpi=300, bbox_inches="tight", pad_inches=0.02)
