"""Diagrams for Chapter 3, Data Models, Topology, and Geometry
(images/data-models-topology/).

Run from the repository root:  python3 scripts/figures/data_models_topology.py
Needs matplotlib and numpy. The quadtree figure uses simulated points with a
fixed random seed, so rerunning gives the same image.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as Poly, FancyArrowPatch, Circle, Rectangle

OUT = "images/data-models-topology"
os.makedirs(OUT, exist_ok=True)


def _frame(ax, title):
    ax.set_title(title, fontsize=11.5, pad=6)
    ax.set_xlim(-0.3, 4.3); ax.set_ylim(-0.3, 4.3)
    ax.set_aspect("equal"); ax.axis("off")


def invalid_geometry():
    fig, axes = plt.subplots(1, 5, figsize=(13, 3.2))
    # 1 self-intersection (bowtie)
    ax = axes[0]; _frame(ax, "Self-intersection")
    pts = [(0.5, 0.5), (3.5, 3.5), (3.5, 0.5), (0.5, 3.5)]
    ax.add_patch(Poly(pts, closed=True, fc=BLUE, alpha=0.35, ec=NAVY, lw=2))
    ax.add_patch(Circle((2, 2), 0.35, fill=False, ec=CLAY, lw=2.2))
    for x, y in pts: ax.plot(x, y, "o", color=NAVY, ms=5)
    # 2 ring order
    ax = axes[1]; _frame(ax, "Wrong ring order")
    sq = [(0.5, 0.5), (3.5, 0.5), (3.5, 3.5), (0.5, 3.5)]  # counterclockwise
    ax.add_patch(Poly(sq, closed=True, fc=BLUE, alpha=0.35, ec=NAVY, lw=2))
    for (x0, y0), (x1, y1) in zip(sq, sq[1:] + sq[:1]):
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        ax.add_patch(FancyArrowPatch((mx - (x1 - x0) * 0.12, my - (y1 - y0) * 0.12),
                                     (mx + (x1 - x0) * 0.12, my + (y1 - y0) * 0.12),
                                     arrowstyle="-|>", mutation_scale=18, color=CLAY, lw=2))
    ax.text(2, 2, "counter-\nclockwise", ha="center", va="center", fontsize=9.5)
    # 3 duplicate vertex
    ax = axes[2]; _frame(ax, "Duplicate vertex")
    ax.add_patch(Poly(sq, closed=True, fc=BLUE, alpha=0.35, ec=NAVY, lw=2))
    for x, y in sq: ax.plot(x, y, "o", color=NAVY, ms=5)
    ax.plot(3.5, 3.5, "o", color=CLAY, ms=12, mfc="none", mew=2)
    ax.plot(3.43, 3.43, "o", color=CLAY, ms=5)
    ax.text(3.0, 2.75, "two vertices,\nsame place", ha="center", fontsize=9.5)
    # 4 hole outside shell
    ax = axes[3]; _frame(ax, "Hole outside shell")
    ax.add_patch(Poly([(0.3, 0.3), (2.6, 0.3), (2.6, 2.6), (0.3, 2.6)], closed=True,
                      fc=BLUE, alpha=0.35, ec=NAVY, lw=2))
    ax.add_patch(Poly([(3.0, 3.0), (4.0, 3.0), (4.0, 4.0), (3.0, 4.0)], closed=True,
                      fc="white", ec=CLAY, lw=2, ls="--"))
    ax.text(3.5, 2.6, "hole", ha="center", fontsize=9.5, color=CLAY)
    # 5 spike
    ax = axes[4]; _frame(ax, "Spike")
    sp = [(0.5, 0.5), (3.5, 0.5), (3.5, 2.0), (4.25, 2.08), (3.5, 2.12), (3.5, 3.5), (0.5, 3.5)]
    ax.add_patch(Poly(sp, closed=True, fc=BLUE, alpha=0.35, ec=NAVY, lw=2))
    ax.add_patch(Circle((3.9, 2.08), 0.42, fill=False, ec=CLAY, lw=2.2))
    fig.tight_layout()
    save(fig, f"{OUT}/invalid-geometry.png")


def relationships():
    fig, axes = plt.subplots(1, 6, figsize=(14, 3.0))
    A = dict(fc=BLUE, alpha=0.55, ec=NAVY, lw=1.8)
    B = dict(fc=POPLAR, alpha=0.55, ec="#B36B00", lw=1.8)
    def sq(x, y, s): return [(x, y), (x + s, y), (x + s, y + s), (x, y + s)]
    panels = [
        ("Disjoint", [(sq(0.2, 0.8, 1.6), A), (sq(2.4, 1.6, 1.6), B)]),
        ("Touches", [(sq(0.4, 1.0, 1.7), A), (sq(2.1, 1.0, 1.7), B)]),
        ("Overlaps", [(sq(0.4, 0.6, 2.0), A), (sq(1.6, 1.6, 2.0), B)]),
        ("Within", [(sq(0.3, 0.3, 3.4), B), (sq(1.3, 1.3, 1.3), A)]),
        ("Crosses", None),
        ("Equals", [(sq(0.6, 0.6, 2.8), B), (sq(0.6, 0.6, 2.8), dict(fc="none", ec=NAVY, lw=2.5, ls="--"))]),
    ]
    for ax, (title, shapes) in zip(axes, panels):
        _frame(ax, title)
        if shapes:
            for pts, kw in shapes:
                ax.add_patch(Poly(pts, closed=True, **kw))
        else:
            ax.add_patch(Poly(sq(1.0, 1.0, 2.0), closed=True, **B))
            ax.plot([0.0, 4.0], [0.6, 3.6], color=NAVY, lw=3)
            ax.plot([0.0, 4.0], [0.6, 3.6], color=BLUE, lw=1.6)
    axes[0].text(0.2, 0.2, "A", color=NAVY, fontweight="bold")
    axes[0].text(3.7, 3.55, "B", color="#B36B00", fontweight="bold")
    fig.tight_layout()
    save(fig, f"{OUT}/relationships.png")


def planar_graph():
    fig, (ax, axt) = plt.subplots(1, 2, figsize=(11, 4.6), gridspec_kw={"width_ratios": [1.25, 1]})
    N = {1: (0, 0), 2: (2, 0), 3: (4, 0), 4: (4, 3), 5: (2, 3), 6: (0, 3)}
    faces = {"F1": [1, 2, 5, 6], "F2": [2, 3, 4, 5]}
    cols = {"F1": DOGWOOD, "F2": SAND}
    for f, ids in faces.items():
        ax.add_patch(Poly([N[i] for i in ids], closed=True, fc=cols[f], ec="none"))
        cx = sum(N[i][0] for i in ids) / 4; cy = sum(N[i][1] for i in ids) / 4
        ax.text(cx, cy, f, ha="center", va="center", fontsize=14, fontweight="bold")
    # F3 a triangle on top of F2 via node 7
    N[7] = (3, 4.6)
    ax.add_patch(Poly([N[5], N[4], N[7]], closed=True, fc=WATER, ec="none"))
    ax.text(3, 3.85, "F3", ha="center", va="center", fontsize=14, fontweight="bold")
    edges = {"E1": (1, 2), "E2": (2, 3), "E3": (3, 4), "E4": (4, 5), "E5": (5, 6),
             "E6": (6, 1), "E7": (2, 5), "E8": (4, 7), "E9": (7, 5)}
    for name, (a, b) in edges.items():
        (x0, y0), (x1, y1) = N[a], N[b]
        hl = name in ("E4", "E7")
        ax.add_patch(FancyArrowPatch((x0, y0), (x1, y1), arrowstyle="-|>", mutation_scale=16,
                                     color=CLAY if hl else NAVY, lw=3 if hl else 2,
                                     shrinkA=7, shrinkB=7))
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        dx, dy = (0.22, 0) if x0 == x1 else (0, -0.25)
        if name in ("E8", "E9"): dx, dy = (0.25 if name == "E8" else -0.3, 0.1)
        ax.text(mx + dx, my + dy, name, ha="center", va="center", fontsize=10,
                color=CLAY if hl else NAVY, fontweight="bold")
    for i, (x, y) in N.items():
        ax.plot(x, y, "o", color=NAVY, ms=10, mec="white", mew=1.5, zorder=5)
        ox = -0.3 if x < 2 or i == 5 else 0.3
        ax.text(x + ox, y + (0.25 if i != 5 else -0.3), f"N{i}", fontsize=9.5, ha="center")
    ax.text(-0.6, 4.3, "F0 (outside)", fontsize=10, color=BASIN)
    ax.set_xlim(-0.8, 4.8); ax.set_ylim(-0.6, 5.0); ax.set_aspect("equal"); ax.axis("off")
    axt.axis("off")
    rows = [["Edge", "From", "To", "Left", "Right"],
            ["E1", "N1", "N2", "F1", "F0"],
            ["E4", "N4", "N5", "F3", "F2"],
            ["E7", "N2", "N5", "F1", "F2"]]
    t = axt.table(cellText=rows[1:], colLabels=rows[0], loc="center", cellLoc="center")
    t.auto_set_font_size(False); t.set_fontsize(11); t.scale(1, 2.0)
    for (r, c), cell in t.get_celld().items():
        cell.set_edgecolor(CORNER)
        if r == 0: cell.set_facecolor(NAVY); cell.get_text().set_color("white"); cell.get_text().set_fontweight("bold")
    axt.set_title("Each edge is stored once,\nwith the faces on its left and right", fontsize=11.5)
    fig.tight_layout()
    save(fig, f"{OUT}/planar-graph.png")


def _quadtree(pts, idx, x0, y0, x1, y1, cap, depth, out):
    """Split a cell into four until it holds at most `cap` points."""
    if len(idx) <= cap or depth >= 9:
        out.append((x0, y0, x1, y1, idx))
        return
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    for a, b, c, d in ((x0, y0, xm, ym), (xm, y0, x1, ym), (x0, ym, xm, y1), (xm, ym, x1, y1)):
        sel = idx[(pts[idx, 0] >= a) & (pts[idx, 0] < c) & (pts[idx, 1] >= b) & (pts[idx, 1] < d)]
        _quadtree(pts, sel, a, b, c, d, cap, depth + 1, out)


def quadtree():
    """A point quadtree on 600 simulated points (three clusters plus scatter),
    and a box query that only has to look inside the cells it overlaps."""
    rng = np.random.default_rng(3)
    parts = [rng.normal((0.28, 0.70), 0.06, (200, 2)), rng.normal((0.70, 0.35), 0.08, (200, 2)),
             rng.normal((0.75, 0.80), 0.04, (100, 2)), rng.uniform(0, 1, (100, 2))]
    pts = np.clip(np.vstack(parts), 0.001, 0.999)
    leaves = []
    _quadtree(pts, np.arange(len(pts)), 0, 0, 1, 1, 12, 0, leaves)
    q = (0.60, 0.28, 0.72, 0.40)          # query box: xmin, ymin, xmax, ymax
    hit = [L for L in leaves if not (L[2] <= q[0] or L[0] >= q[2] or L[3] <= q[1] or L[1] >= q[3])]
    checked = np.concatenate([L[4] for L in hit]) if hit else np.array([], int)
    inside = ((pts[:, 0] >= q[0]) & (pts[:, 0] <= q[2]) & (pts[:, 1] >= q[1]) & (pts[:, 1] <= q[3]))
    fig, axes = plt.subplots(1, 2, figsize=(12, 6))
    for k, ax in enumerate(axes):
        for (a, b, c, d, idx) in leaves:
            h = k == 1 and any(a == L[0] and b == L[1] and c == L[2] for L in hit)
            ax.add_patch(Rectangle((a, b), c - a, d - b, fc=SAND if h else "none",
                                   ec=BASIN, lw=0.6))
        if k == 0:
            ax.plot(pts[:, 0], pts[:, 1], "o", ms=2.6, color=NAVY)
            ax.set_title(f"A quadtree: {len(leaves)} cells, at most 12 points each", loc="left", fontsize=11.5)
        else:
            ax.plot(pts[:, 0], pts[:, 1], "o", ms=2.4, color=CORNER)
            ax.plot(pts[checked, 0], pts[checked, 1], "o", ms=2.8, color=POPLAR)
            ax.plot(pts[inside, 0], pts[inside, 1], "o", ms=3.4, color=CLAY)
            ax.add_patch(Rectangle((q[0], q[1]), q[2] - q[0], q[3] - q[1], fc="none", ec=CLAY, lw=2.2))
            ax.set_title(f"A box query checks {len(checked)} of {len(pts)} points", loc="left", fontsize=11.5)
            ax.text(0.0, -0.06, f"Shaded: the {len(hit)} cells the box overlaps. Orange: points checked. "
                    f"Red: the {inside.sum()} points inside the box.",
                    transform=ax.transAxes, fontsize=9, color=BASIN, va="top")
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
    fig.tight_layout()
    save(fig, f"{OUT}/quadtree.png")
    print(f"quadtree: {len(leaves)} leaves, query checks {len(checked)} of {len(pts)}, "
          f"{inside.sum()} inside, {len(hit)} cells")


if __name__ == "__main__":
    invalid_geometry()
    relationships()
    planar_graph()
    quadtree()
