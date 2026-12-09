"""Diagrams for Chapter 17, Automation, Scripting, and Reproducible GIS
(images/automation-reproducibility/).

Run from the repository root:  python3 scripts/figures/automation_reproducibility.py
Needs matplotlib only. Three diagrams come from the earlier chapters on
reproducible workflows and on ArcPy (the model diagram now has an iterator);
the ladder from clicks to a scheduled task is new.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch, Rectangle, Polygon

OUT = "images/automation-reproducibility"
os.makedirs(OUT, exist_ok=True)


def arrow(ax, a, b, color=NAVY, lw=1.5, style="-|>"):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle=style, mutation_scale=15,
                                 color=color, lw=lw))


def rbox(ax, x, y, w, h, fc, ec=NAVY, lw=1.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=fc, ec=ec, lw=lw))


def repro_matrix():
    fig, ax = plt.subplots(figsize=(8.6, 5.6))
    cells = {
        (0, 1): ("Reproducible", "Rerun a Durham analysis\nwith its own files and steps", PINE),
        (1, 1): ("Replicable", "Run the same steps\non Wake County data", BLUE),
        (0, 0): ("Robust", "Same Durham data, but\nwalking distance on streets", POPLAR),
        (1, 0): ("Generalizable", "New data and new methods\nstill find the same pattern", BERRY),
    }
    for (cx, cy), (title, ex, col) in cells.items():
        ax.add_patch(FancyBboxPatch((cx + 0.04, cy + 0.04), 0.92, 0.92,
                                    boxstyle="round,pad=0,rounding_size=0.05",
                                    fc=col, alpha=0.16, ec=col, lw=2))
        ax.text(cx + 0.5, cy + 0.64, title, ha="center", va="center", fontsize=16,
                fontweight="bold", color=NAVY)
        ax.text(cx + 0.5, cy + 0.34, ex, ha="center", va="center", fontsize=10.5, color=NAVY)
    ax.text(0.5, 2.08, "Same data", ha="center", fontsize=12.5, fontweight="bold")
    ax.text(1.5, 2.08, "Different data", ha="center", fontsize=12.5, fontweight="bold")
    ax.text(-0.08, 1.5, "Same\nmethods", ha="right", va="center", fontsize=12.5, fontweight="bold")
    ax.text(-0.08, 0.5, "Different\nmethods", ha="right", va="center", fontsize=12.5, fontweight="bold")
    ax.set_xlim(-0.55, 2.05); ax.set_ylim(-0.05, 2.25); ax.axis("off")
    save(fig, f"{OUT}/repro-matrix.png")


def model_diagram():
    """A food access model with an iterator, value variables, and inline substitution."""
    fig, ax = plt.subplots(figsize=(13.5, 5.6))
    DATA, TOOL, DER, ITER, VAL = "#BFD9F2", "#FFE38A", "#C6E8B8", "#F6C9A8", "#E3DDF3"

    def oval(x, y, text, fc, p=False, w=1.9):
        ax.add_patch(Ellipse((x, y), w, 0.8, fc=fc, ec=NAVY, lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5)
        if p:
            ax.text(x + w / 2 - 0.08, y + 0.38, "P", fontsize=9.5, fontweight="bold", color=NAVY,
                    bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec=NAVY, lw=1))

    def box(x, y, text, fc=TOOL, w=1.8):
        ax.add_patch(FancyBboxPatch((x - w / 2, y - 0.38), w, 0.76,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=fc, ec=NAVY, lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=9.5)

    def ar(a, b):
        arrow(ax, a, b, lw=1.3)

    yT, yS, yM = 3.0, 1.0, 2.0
    # iterator row
    oval(0.9, yT, "Tracts folder", DATA, p=True)
    box(3.1, yT, "Iterate Files\n(tracts_*.csv)", fc=ITER)
    oval(5.3, yT + 0.55, "File", DER, w=1.3)
    oval(5.3, yT - 0.55, "Name", VAL, w=1.3)
    box(7.4, yT + 0.55, "XY Table\nTo Point")
    oval(9.5, yT + 0.55, "Tract points", DER)
    # stores row
    oval(0.9, yS, "Stores", DATA, p=True)
    box(3.1, yS, "Select\n(supermarkets)")
    oval(5.3, yS, "Supermarkets", DER)
    box(9.5, yM - 0.35, "Near")
    oval(11.6, yM - 0.35, "Points with\nNEAR_DIST", DER)
    box(11.6, yS - 0.55, "Calculate Field\nDIST_MI, LOW_ACC")
    oval(9.0, yS - 0.55, "urban_mi = 1", VAL, p=True, w=1.7)
    oval(9.0, yS - 1.45, "rural_mi = 10", VAL, p=True, w=1.7)
    oval(11.6, yS - 1.75, "low_access_%Name%", DER, p=True, w=2.5)
    ar((1.85, yT), (2.2, yT)); ar((4.0, yT + 0.15), (4.65, yT + 0.5)); ar((4.0, yT - 0.15), (4.65, yT - 0.5))
    ar((5.95, yT + 0.55), (6.5, yT + 0.55)); ar((8.3, yT + 0.55), (8.55, yT + 0.55))
    ar((1.85, yS), (2.2, yS)); ar((4.0, yS), (4.35, yS))
    ar((9.5, yT + 0.15), (9.5, yM + 0.03)); ar((6.25, yS + 0.15), (8.6, yM - 0.45))
    ar((10.4, yM - 0.35), (10.65, yM - 0.35)); ar((11.6, yM - 0.75), (11.6, yS - 0.17))
    ar((9.85, yS - 0.55), (10.7, yS - 0.55)); ar((9.85, yS - 1.45), (10.7, yS - 0.75))
    ar((11.6, yS - 0.93), (11.6, yS - 1.35))
    # dashed inline-substitution link from Name to the output, routed around the tools
    ax.plot([5.95, 7.95, 7.95, 11.6], [yT - 0.55, yT - 0.55, yS - 2.2, yS - 2.2],
            color=BERRY, lw=1.2, ls="--")
    ax.add_patch(FancyArrowPatch((11.6, yS - 2.2), (11.6, yS - 2.13), arrowstyle="-|>",
                                 mutation_scale=12, color=BERRY, lw=1.2))
    ax.text(8.1, yS - 2.3, "%Name% fills in the output name", color=BERRY, fontsize=9.5,
            style="italic", va="top")
    for x, lab, fc in [(0.9, "Input data", DATA), (2.85, "Tool", TOOL), (4.45, "Iterator", ITER),
                       (6.25, "Derived data", DER), (8.4, "Value", VAL)]:
        ax.add_patch(FancyBboxPatch((x - 0.25, 4.05), 0.5, 0.25, boxstyle="round,pad=0.02", fc=fc, ec=NAVY))
        ax.text(x + 0.35, 4.175, lab, va="center", fontsize=9.5)
    ax.set_xlim(-0.2, 13.2); ax.set_ylim(-1.7, 4.45); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/model-diagram.png")


def cursor():
    fig, ax = plt.subplots(figsize=(12.5, 5.4))
    cols = ["TRACT_ID", "URBAN", "DIST_MI", "LOW_ACC"]
    widths = [1.9, 0.9, 1.1, 1.1]
    rows = [["063-001", "0", "3.12", "0"],
            ["063-002", "1", "0.88", "0"],
            ["063-003", "1", "1.42", "0"],
            ["063-004", "0", "4.75", "0"],
            ["063-005", "1", "0.31", "0"]]
    x0, y0, rh = 1.3, 4.3, 0.55
    xs = [x0]
    for w in widths[:-1]:
        xs.append(xs[-1] + w)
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
    yc = y0 - 3 * rh + rh / 2
    arrow(ax, (0.2, yc), (1.2, yc), color=CLAY, lw=2.5)
    ax.text(0.15, yc + 0.32, "cursor", fontsize=11, color=CLAY, fontweight="bold")
    ax.text(0.15, yc - 0.5, "one row\nat a time", fontsize=9, color=BASIN)
    yi = y0 - 6 * rh - 0.15
    for x, w, v in zip(xs, widths, ["063-061", "1", "2.10", "1"]):
        ax.add_patch(Rectangle((x, yi), w, rh, fc=DOGWOOD, ec=PINE, lw=1.2, ls="--"))
        ax.text(x + w / 2, yi + rh / 2, v, ha="center", va="center", fontsize=10, color=PINE)
    right = xs[-1] + widths[-1]
    bx, bw, bh = 7.2, 5.0, 1.05
    specs = [
        (3.75, "SearchCursor: reads", "fields (\"URBAN\", \"DIST_MI\")\nrow is the tuple (1, 1.42)", BLUE),
        (2.45, "UpdateCursor: reads and writes", "row[2] = 1   # 3rd field, LOW_ACC\ncur.updateRow(row)", POPLAR),
        (yi - 0.25, "InsertCursor: adds a row", "cur.insertRow((\"063-061\", 1, 2.10, 1))", PINE),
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


def ladder():
    """From clicks to a scheduled task: what each step records and what runs it."""
    fig, ax = plt.subplots(figsize=(13.5, 5.0))
    steps = [
        ("Clicks", "Tool dialogs in Pro", "History pane lists\nwhat you ran", FOG),
        ("Model", "ModelBuilder in a\n.atbx toolbox", "A diagram with\nparameters", "#FFF1C4"),
        ("Script or\nPro notebook", "ArcPy in a .py file\nor an .ipynb", "Plain-text steps,\nloops, and checks", "#D7E8F6"),
        ("ArcGIS Online\nnotebook", "Notebook item in\nArcGIS Online", "Runs in the cloud;\nshared like any item", "#D6EEDC"),
        ("Scheduled\ntask", "A notebook task\non a timetable", "Reruns with no one\nat the keyboard", DOGWOOD),
    ]
    w, h, gap = 2.3, 1.35, 0.42
    for i, (title, where, records, fc) in enumerate(steps):
        x = i * (w + gap)
        rbox(ax, x, 2.15, w, h, fc=fc)
        ax.text(x + w / 2, 2.15 + h / 2, title, ha="center", va="center", fontsize=12.5,
                fontweight="bold")
        ax.text(x + w / 2, 1.62, where, ha="center", va="center", fontsize=9.5, color=BASIN)
        ax.text(x + w / 2, 0.88, records, ha="center", va="center", fontsize=9.5, color=NAVY)
        if i < len(steps) - 1:
            arrow(ax, (x + w + 0.03, 2.15 + h / 2), (x + w + gap - 0.03, 2.15 + h / 2))
    total = len(steps) * w + (len(steps) - 1) * gap
    ax.text(-0.15, 1.62, "Where", ha="right", va="center", fontsize=10, fontweight="bold", color=BASIN)
    ax.text(-0.15, 0.88, "Record", ha="right", va="center", fontsize=10, fontweight="bold", color=NAVY)
    arrow(ax, (0.1, 0.2), (total - 0.1, 0.2), color=PINE, lw=2.2)
    ax.text(total / 2, -0.12, "More repeatable and easier to share, but more to set up, document, and check",
            ha="center", va="center", fontsize=10.5, color=PINE)
    # credit marker over the cloud steps
    for i in (3, 4):
        x = i * (w + gap)
        ax.text(x + w - 0.12, 2.15 + h - 0.17, "may use credits", ha="right", va="center", fontsize=8.5,
                color=CLAY, fontweight="bold")
    ax.set_xlim(-1.0, total + 0.1); ax.set_ylim(-0.35, 3.65); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/ladder.png")


if __name__ == "__main__":
    repro_matrix()
    model_diagram()
    cursor()
    ladder()
