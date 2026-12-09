"""Diagrams for Chapter 5, Reproducible Workflows, AI, and ModelBuilder
(images/reproducible-workflows/).

Run from the repository root:  python3 scripts/figures/reproducible_workflows.py
Needs matplotlib only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Ellipse, FancyArrowPatch

OUT = "images/reproducible-workflows"
os.makedirs(OUT, exist_ok=True)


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
    fig, ax = plt.subplots(figsize=(13, 4.6))
    DATA, TOOL, DER = "#BFD9F2", "#FFE38A", "#C6E8B8"

    def oval(x, y, text, fc, p=False):
        ax.add_patch(Ellipse((x, y), 1.9, 0.8, fc=fc, ec=NAVY, lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=10)
        if p:
            ax.text(x + 0.86, y + 0.38, "P", fontsize=10, fontweight="bold", color=NAVY,
                    bbox=dict(boxstyle="circle,pad=0.15", fc="white", ec=NAVY, lw=1))

    def box(x, y, text):
        ax.add_patch(FancyBboxPatch((x - 0.9, y - 0.38), 1.8, 0.76,
                                    boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=TOOL, ec=NAVY, lw=1.5))
        ax.text(x, y, text, ha="center", va="center", fontsize=10)

    def arrow(a, b):
        ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14,
                                     color=NAVY, lw=1.4))
    yT, yS, yM = 2.6, 0.6, 1.6
    oval(0.9, yT, "Census tracts", DATA, p=True)
    box(3.2, yT, "Feature To Point")
    oval(5.5, yT, "Tract centers", DER)
    oval(0.9, yS, "Grocery stores", DATA, p=True)
    box(3.2, yS, "Select\n(supermarkets only)")
    oval(5.5, yS, "Supermarkets", DER)
    box(7.8, yM, "Near\n(geodesic)")
    oval(10.0, yM, "Centers with\ndistance", DER)
    box(12.3, yM, "Calculate Field\n(LOW_ACCESS)")
    oval(12.3, yM - 1.25, "Low access\ntracts", DER, p=True)
    arrow((1.85, yT), (2.3, yT)); arrow((4.1, yT), (4.55, yT))
    arrow((1.85, yS), (2.3, yS)); arrow((4.1, yS), (4.55, yS))
    arrow((6.3, yT - 0.25), (6.95, yM + 0.2)); arrow((6.3, yS + 0.25), (6.95, yM - 0.2))
    arrow((8.7, yM), (9.05, yM)); arrow((10.95, yM), (11.4, yM))
    arrow((12.3, yM - 0.38), (12.3, yM - 0.85))
    for x, lab, fc in [(0.9, "Input data", DATA), (3.2, "Tool", TOOL), (5.5, "Derived data", DER)]:
        ax.add_patch(FancyBboxPatch((x - 0.25, 3.45), 0.5, 0.25, boxstyle="round,pad=0.02", fc=fc, ec=NAVY))
        ax.text(x + 0.35, 3.575, lab, va="center", fontsize=9.5)
    ax.set_xlim(-0.2, 13.4); ax.set_ylim(-0.1, 3.85); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/model-diagram.png")


if __name__ == "__main__":
    repro_matrix()
    model_diagram()
