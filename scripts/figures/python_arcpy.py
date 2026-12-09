"""Diagrams for Chapter 6, Automating GIS with Python and ArcPy
(images/python-arcpy/).

Run from the repository root:  python3 scripts/figures/python_arcpy.py
Needs matplotlib only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

OUT = "images/python-arcpy"
os.makedirs(OUT, exist_ok=True)


def arrow(ax, a, b, color=NAVY, lw=1.5, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=15,
                                 color=color, lw=lw))


def rbox(ax, x, y, w, h, fc, ec=NAVY, lw=1.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=lw))


def cursor():
    fig, ax = plt.subplots(figsize=(12.5, 5.4))
    cols = ["GEOID10", "Urban", "DIST_MI", "LOW_ACC"]
    widths = [1.9, 0.9, 1.1, 1.1]
    rows = [["37063000101", "1", "0.62", "0"],
            ["37063000102", "1", "0.88", "0"],
            ["37063001503", "1", "1.42", "0"],
            ["37063002007", "0", "4.75", "0"],
            ["37063002100", "1", "0.31", "0"]]
    x0, y0, rh = 1.3, 4.3, 0.55
    xs = [x0]
    for w in widths[:-1]:
        xs.append(xs[-1] + w)
    # header
    for x, w, c in zip(xs, widths, cols):
        ax.add_patch(Rectangle((x, y0), w, rh, fc=NAVY, ec="white", lw=1))
        ax.text(x + w / 2, y0 + rh / 2, c, ha="center", va="center", color="white",
                fontsize=10, fontweight="bold")
    for i, r in enumerate(rows):
        y = y0 - (i + 1) * rh
        hl = i == 2
        for x, w, v in zip(xs, widths, r):
            ax.add_patch(Rectangle((x, y), w, rh, fc=SAND if hl else ("white" if i % 2 else FOG),
                                   ec=CORNER, lw=1))
            ax.text(x + w / 2, y + rh / 2, v, ha="center", va="center", fontsize=10,
                    fontweight="bold" if hl else "normal")
    # cursor arrow
    yc = y0 - 3 * rh + rh / 2
    arrow(ax, (0.2, yc), (1.2, yc), color=CLAY, lw=2.5)
    ax.text(0.15, yc + 0.32, "cursor", fontsize=11, color=CLAY, fontweight="bold")
    ax.text(0.15, yc - 0.5, "one row\nat a time", fontsize=9, color=BASIN)
    # new row for insert
    yi = y0 - 6 * rh - 0.15
    for x, w, v in zip(xs, widths, ["37063002200", "1", "2.10", "1"]):
        ax.add_patch(Rectangle((x, yi), w, rh, fc=DOGWOOD, ec=PINE, lw=1.2, ls="--"))
        ax.text(x + w / 2, yi + rh / 2, v, ha="center", va="center", fontsize=10, color=PINE)
    right = xs[-1] + widths[-1]
    # boxes
    bx, bw, bh = 7.2, 5.0, 1.05
    specs = [
        (3.75, "SearchCursor: reads", "fields (\"Urban\", \"DIST_MI\")\nrow is the tuple (1, 1.42)", BLUE),
        (2.45, "UpdateCursor: reads and writes", "row[2] = 1   # 3rd field, LOW_ACC\ncur.updateRow(row)", POPLAR),
        (yi - 0.25, "InsertCursor: adds a row", "cur.insertRow((\"37063002200\", 1, 2.10, 1))", PINE),
    ]
    for y, title, body, col in specs:
        rbox(ax, bx, y, bw, bh, fc="white", ec=col, lw=2)
        ax.text(bx + 0.18, y + bh - 0.27, title, fontsize=11, fontweight="bold", color=NAVY, va="center")
        ax.text(bx + 0.18, y + 0.36, body, fontsize=9.5, color=NAVY, va="center", family="DejaVu Sans Mono")
    arrow(ax, (right + 0.05, yc + 0.08), (bx - 0.05, 3.75 + bh / 2), color=BLUE)
    arrow(ax, (right + 0.05, yc - 0.08), (bx - 0.05, 2.45 + bh / 2), color=POPLAR)
    arrow(ax, (bx - 0.05, yi - 0.25 + bh / 2), (right + 0.05, yi + rh / 2), color=PINE)
    ax.set_xlim(0, 12.4); ax.set_ylim(yi - 0.45, y0 + rh + 0.15); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/cursor.png")


def mp_tree():
    fig, ax = plt.subplots(figsize=(12, 6.2))

    def node(x, y, w, title, sub, fc):
        rbox(ax, x - w / 2, y - 0.45, w, 0.9, fc=fc)
        ax.text(x, y + 0.15, title, ha="center", va="center", fontsize=12, fontweight="bold")
        ax.text(x, y - 0.2, sub, ha="center", va="center", fontsize=9, color=BASIN,
                family="DejaVu Sans Mono")

    LIGHT_BLUE, LIGHT_GREEN, LIGHT_GOLD = "#D7E8F6", "#D6EEDC", "#FFF1C4"
    node(6, 5.4, 4.4, "ArcGISProject", 'arcpy.mp.ArcGISProject("CURRENT")', FOG)
    node(3, 3.7, 3.0, "Maps", "aprx.listMaps()", LIGHT_BLUE)
    node(9, 3.7, 3.0, "Layouts", "aprx.listLayouts()", LIGHT_GOLD)
    node(3, 2.0, 3.6, "Layers", "m.listLayers()", LIGHT_BLUE)
    node(9, 2.0, 3.0, "Elements", "lyt.listElements()", LIGHT_GOLD)
    node(7.4, 0.3, 3.0, "Map frame", "mf.camera.setExtent()", LIGHT_GOLD)
    node(10.6, 0.3, 2.8, "Text", "title.text = ...", LIGHT_GOLD)
    node(3, 0.3, 3.6, "Layer properties", "definitionQuery, visible", LIGHT_BLUE)
    # export box
    rbox(ax, 11.25, 3.25, 2.1, 0.9, fc=DOGWOOD, ec=PINE)
    ax.text(12.3, 3.85, "Export", ha="center", va="center", fontsize=12, fontweight="bold", color=PINE)
    ax.text(12.3, 3.48, "exportToPDF()\nexportToPNG()", ha="center", va="center", fontsize=8.5,
            family="DejaVu Sans Mono", color=PINE)
    for a, b in [((5.0, 4.95), (3.4, 4.15)), ((7.0, 4.95), (8.6, 4.15)),
                 ((3, 3.25), (3, 2.45)), ((9, 3.25), (9, 2.45)),
                 ((3, 1.55), (3, 0.75)), ((8.6, 1.55), (7.7, 0.75)), ((9.4, 1.55), (10.3, 0.75))]:
        arrow(ax, a, b)
    arrow(ax, (10.5, 3.7), (11.2, 3.7), color=PINE)
    ax.text(0.9, 5.4, "Start from\nthe project", ha="center", va="center", fontsize=10, color=BASIN)
    ax.set_xlim(0, 13.5); ax.set_ylim(-0.3, 6.0); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/arcpy-mp.png")


if __name__ == "__main__":
    cursor()
    mp_tree()
