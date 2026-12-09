"""Diagrams for Chapter 8, Finding and Acquiring Data (images/data-acquisition/).

Run from the repository root:  python3 scripts/figures/data_acquisition.py
Needs matplotlib only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

OUT = "images/data-acquisition"
os.makedirs(OUT, exist_ok=True)


def access_ladder():
    rows = [
        ("1  Download a file", "zip / CSV",
         "You get the whole dataset (zipped shapefile, CSV, GeoTIFF).\nYours to keep and rerun, but large, and it can go out of date.", PINE),
        ("2  Use a web service", "map / feature\nservice",
         "The service sends what you ask to see, such as features in the view.\nAlways current, but only while the service stays online.", BLUE),
        ("3  Query an API", "request ->\nJSON",
         "You send a request with parameters; it returns just the rows and fields.\nThe request is an exact, repeatable record of what you asked for.", CLAY),
        ("4  Read a cloud-native file", "COG, GeoParquet,\nZarr",
         "Software reads only the parts it needs over the web,\nsuch as a few tiles of a 2 GB scene. The rest is never downloaded.", DUSK),
    ]
    fig, ax = plt.subplots(figsize=(14, 6.4))
    ax.set_xlim(0, 14); ax.set_ylim(0, 6.6); ax.axis("off")
    for i, (label, icon, note, col) in enumerate(rows):
        y = 5.2 - i * 1.5
        ax.add_patch(FancyBboxPatch((0.2, y), 3.3, 1.1, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=col, ec=NAVY, lw=1.2))
        ax.text(1.85, y + 0.55, label, ha="center", va="center", fontsize=12, fontweight="bold", color="white")
        ax.add_patch(FancyBboxPatch((3.8, y + 0.1), 1.9, 0.9, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=FOG, ec=NAVY, lw=1))
        ax.text(4.75, y + 0.55, icon, ha="center", va="center", fontsize=9.5, family="DejaVu Sans Mono", color=NAVY)
        ax.text(6.0, y + 0.55, note, va="center", fontsize=10.5, color=NAVY)
    ax.add_patch(FancyArrowPatch((13.7, 6.1), (13.7, 0.4), arrowstyle="-|>", mutation_scale=18, color=NAVY, lw=1.5))
    ax.text(13.55, 3.25, "less downloaded,\nmore dependence on\nthe provider", rotation=90, ha="right", va="center",
            fontsize=9.5, color=NAVY)
    save(fig, f"{OUT}/access-ladder.png")


def cog():
    fig, ax = plt.subplots(figsize=(12.5, 5.6))
    ax.set_xlim(0, 12.5); ax.set_ylim(0, 6); ax.axis("off")
    # file bar
    x0, y0, h = 0.3, 4.6, 0.6
    segs = [("header\n+ index", 1.0, SAND), ("overview 2", 0.9, POPLAR), ("overview 1", 1.0, POPLAR)]
    x = x0
    for name, w, col in segs:
        ax.add_patch(Rectangle((x, y0), w, h, fc=col, ec=NAVY, lw=1))
        ax.text(x + w / 2, y0 + h / 2, name, ha="center", va="center", fontsize=8)
        x += w
    tiles_x0 = x
    tw = 0.19
    hi_idx = {6, 7, 14, 15}
    for k in range(24):
        ax.add_patch(Rectangle((x, y0), tw, h, fc=CLAY if k in hi_idx else FOG, ec=NAVY, lw=0.6))
        x += tw
    ax.text(x0, y0 + h + 0.25, "One COG file, in byte order", fontsize=11, fontweight="bold", color=NAVY)
    ax.text(tiles_x0 + 12 * tw, y0 - 0.3, "full-resolution tiles", ha="center", fontsize=9, color=NAVY)
    # image grid
    gx, gy, n, s = 8.2, 0.4, 6, 0.6
    for r in range(n):
        for c in range(n):
            k = r * n + c
            hi = (r, c) in {(2, 2), (2, 3), (3, 2), (3, 3)}
            ax.add_patch(Rectangle((gx + c * s, gy + (n - 1 - r) * s), s, s,
                                   fc=CLAY if hi else LAND, ec=NAVY, lw=0.6, alpha=0.95))
    ax.text(gx + n * s / 2, gy + n * s + 0.2, "The scene, stored as tiles", ha="center", fontsize=11,
            fontweight="bold", color=NAVY)
    ax.text(gx + 3 * s, gy + 3 * s, "view", ha="center", va="center", fontsize=9, color="white", fontweight="bold")
    # arrows from highlighted tiles to bar
    targets = [tiles_x0 + (k + 0.5) * tw for k in sorted(hi_idx)]
    for t in targets:
        ax.add_patch(FancyArrowPatch((gx + 3 * s, gy + 4 * s), (t, y0 - 0.05), arrowstyle="-|>",
                                     mutation_scale=10, color=CLAY, lw=1, connectionstyle="arc3,rad=0.15"))
    ax.add_patch(FancyArrowPatch((gx - 0.2, gy + 5.5 * s), (x0 + 0.5, y0 - 0.05), arrowstyle="-|>",
                                 mutation_scale=10, color=NAVY, lw=1, ls="--", connectionstyle="arc3,rad=-0.2"))
    ax.text(0.3, 2.6, "1. Read the header and index first.\n"
                      "2. Request only the tiles that cover the view,\n    by their byte ranges (red).\n"
                      "3. The rest of the file is never downloaded.",
            fontsize=10.5, color=NAVY, va="top")
    save(fig, f"{OUT}/cog.png")


if __name__ == "__main__":
    access_ladder()
    cog()
