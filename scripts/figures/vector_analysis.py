"""Diagrams for Chapter 6, Vector Analysis (images/vector-analysis/).

Run from the repository root:  python3 scripts/figures/vector_analysis.py
Needs matplotlib, numpy, and shapely 2. All shapes, people, and places are
synthetic, made with a fixed random seed. Overlays, areal-weighted and
dasymetric estimates, Thiessen polygons, near distances, and Douglas-Peucker
simplifications are computed here with shapely, so rerunning gives the same
images and the same numbers (printed to the console for the captions).
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
import shapely
from shapely.geometry import Polygon, Point, LineString, MultiPoint, box
from shapely.ops import unary_union

OUT = "images/vector-analysis"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(6)


def draw(ax, geom, fc, ec=NAVY, lw=1.2, alpha=1.0, z=1, ls="-", hatch=None):
    """Fill a Polygon or MultiPolygon (holes drawn white-free with even-odd paths)."""
    from matplotlib.path import Path
    from matplotlib.patches import PathPatch
    polys = getattr(geom, "geoms", [geom])
    for p in polys:
        if p.is_empty or p.geom_type != "Polygon":
            continue
        verts, codes = [], []
        for ring in [p.exterior, *p.interiors]:
            xy = np.asarray(ring.coords)
            verts += xy.tolist()
            codes += [Path.MOVETO] + [Path.LINETO] * (len(xy) - 2) + [Path.CLOSEPOLY]
        ax.add_patch(PathPatch(Path(verts, codes), fc=fc, ec=ec, lw=lw, alpha=alpha, zorder=z, ls=ls, hatch=hatch))


def label(ax, geom, text, size=9.5, color=NAVY, weight="normal"):
    p = geom.representative_point() if geom.geom_type != "MultiPolygon" else max(geom.geoms, key=lambda g: g.area).representative_point()
    ax.text(p.x, p.y, text, ha="center", va="center", fontsize=size, color=color, fontweight=weight, zorder=6)


# 1. Overlay logic -----------------------------------------------------------
A1 = box(0, 0, 4, 5)
A2 = box(4, 0, 8, 5)
B = Point(4.7, 3.7).buffer(2.4, 64)
A = unary_union([A1, A2])
C_A, C_B, C_AB = "#A9CDE8", GINKGO, DOGWOOD    # A only, B only, both
AXY = {"A1": (1.1, 0.5), "A2": (7.2, 0.5)}   # label spots for the A-only pieces

fig, axs = plt.subplots(2, 3, figsize=(12.5, 8.2))
panels = ["Inputs: A (two polygons) and B", "Intersect: A AND B", "Union: A OR B",
          "Identity: all of A, with B where it overlaps", "Erase: A NOT B", "Clip: A cut to B's outline"]
for ax, title in zip(axs.flat, panels):
    ax.set_title(title, fontsize=11.5)
    ax.set_xlim(-0.6, 8.6); ax.set_ylim(-0.6, 6.6); ax.set_aspect("equal"); ax.axis("off")
# inputs
ax = axs[0, 0]
draw(ax, A1, C_A, alpha=0.9); draw(ax, A2, C_A, alpha=0.9)
draw(ax, B, "none", ec=CLAY, lw=2.2, z=3)
ax.text(1.0, 0.6, "A1", fontsize=11, fontweight="bold"); ax.text(6.6, 0.6, "A2", fontsize=11, fontweight="bold")
ax.text(7.3, 5.9, "B", fontsize=11, fontweight="bold", color=CLAY)
# intersect
ax = axs[0, 1]
for a, n in [(A1, "A1"), (A2, "A2")]:
    g = a.intersection(B); draw(ax, g, C_AB); label(ax, g, f"{n} + B")
# union
ax = axs[0, 2]
for a, n in [(A1, "A1"), (A2, "A2")]:
    g = a.intersection(B); draw(ax, g, C_AB); label(ax, g, f"{n} + B")
    g = a.difference(B); draw(ax, g, C_A); ax.text(*AXY[n], f"{n} only", ha="center", fontsize=9.5)
g = B.difference(A); draw(ax, g, C_B); label(ax, g, "B only")
# identity
ax = axs[1, 0]
for a, n in [(A1, "A1"), (A2, "A2")]:
    g = a.intersection(B); draw(ax, g, C_AB); label(ax, g, f"{n} + B")
    g = a.difference(B); draw(ax, g, C_A); ax.text(*AXY[n], n, ha="center", fontsize=9.5)
draw(ax, B.difference(A), "none", ec=BASIN, lw=1, ls="--", z=0)
# erase
ax = axs[1, 1]
for a, n in [(A1, "A1"), (A2, "A2")]:
    g = a.difference(B); draw(ax, g, C_A); ax.text(*AXY[n], n, ha="center", fontsize=9.5)
draw(ax, B, "none", ec=BASIN, lw=1, ls="--", z=0)
# clip
ax = axs[1, 2]
for a, n in [(A1, "A1"), (A2, "A2")]:
    g = a.intersection(B); draw(ax, g, C_A); label(ax, g, n)
draw(ax, B, "none", ec=BASIN, lw=1, ls="--", z=0)
fig.legend(handles=[Patch(fc=C_A, ec=NAVY, label="Carries A's attributes only"),
                    Patch(fc=C_AB, ec=NAVY, label="Carries A's and B's attributes"),
                    Patch(fc=C_B, ec=NAVY, label="Carries B's attributes only"),
                    Line2D([], [], color=BASIN, ls="--", label="Outline of B, not in the output")],
           loc="lower center", ncol=4, frameon=False, fontsize=10, bbox_to_anchor=(0.5, -0.01))
fig.subplots_adjust(hspace=0.15, wspace=0.05, bottom=0.07)
print("overlay piece counts: intersect 2, union 5, identity 4, erase 2, clip 2")
save(fig, f"{OUT}/overlay-logic.png")


# 2. Areal weighting and dasymetric weighting --------------------------------
# Three source tracts in a 3 km x 2 km box; a target watershed cuts across them.
T = [box(0, 0, 1000, 2000), box(1000, 0, 2000, 2000), box(2000, 0, 3000, 2000)]
names = ["Tract 1", "Tract 2", "Tract 3"]
t = np.linspace(0, 1, 60)
west = [(650 + 120 * np.sin(6 * s), 2000 * s) for s in t]            # wavy west divide
east = [(2350 + 150 * np.sin(5 * s + 1), 2000 * (1 - s)) for s in t]  # wavy east divide
W = Polygon(west + east).buffer(0)
# Residential land (where people actually live)
res = unary_union([box(80, 1300, 560, 1900), box(1150, 150, 1550, 700), box(1450, 1250, 1900, 1850),
                   box(2500, 200, 2950, 900), box(2150, 1400, 2500, 1900)])
# People: 92% in residential land, the rest scattered
def pts_in(geom, n):
    out = []
    minx, miny, maxx, maxy = geom.bounds
    while len(out) < n:
        x = rng.uniform(minx, maxx, n * 3); y = rng.uniform(miny, maxy, n * 3)
        m = shapely.contains_xy(geom, x, y)
        out += list(zip(x[m], y[m]))
    return np.array(out[:n])
people = np.vstack([pts_in(res.intersection(T[0]), 1100), pts_in(res.intersection(T[1]), 1500),
                    pts_in(res.intersection(T[2]), 900),
                    pts_in(T[0].difference(res), 90), pts_in(T[1].difference(res), 120), pts_in(T[2].difference(res), 80)])
true_in = int(shapely.contains_xy(W, people[:, 0], people[:, 1]).sum())
pop = [int(shapely.contains_xy(tr, people[:, 0], people[:, 1]).sum()) for tr in T]
aw = [p * tr.intersection(W).area / tr.area for p, tr in zip(pop, T)]
dw = [p * tr.intersection(W).intersection(res).area / tr.intersection(res).area for p, tr in zip(pop, T)]
print("tract pops", pop, "area shares", [round(tr.intersection(W).area / tr.area, 3) for tr in T])
print("res shares", [round(tr.intersection(W).intersection(res).area / tr.intersection(res).area, 3) for tr in T])
print("areal-weighted", [round(v) for v in aw], round(sum(aw)), "dasymetric", [round(v) for v in dw], round(sum(dw)), "true", true_in)

fig, axs = plt.subplots(1, 2, figsize=(12.5, 5.4))
for k, ax in enumerate(axs):
    for tr in T:
        draw(ax, tr, "white", ec=NAVY, lw=1.4, z=0)
    if k == 1:
        draw(ax, res, SAND, ec=POPLAR, lw=0.8, z=1)
    for i, tr in enumerate(T):
        piece = tr.intersection(W) if k == 0 else tr.intersection(W).intersection(res)
        draw(ax, piece, DOGWOOD if k == 0 else POPLAR, ec="none", alpha=0.75 if k == 0 else 0.6, z=2)
    draw(ax, W, "none", ec=PINE, lw=2.6, z=4)
    ax.scatter(people[:, 0], people[:, 1], s=1.2, color=BASIN, alpha=0.55, zorder=3, lw=0)
    for i, tr in enumerate(T):
        if k == 0:
            share = tr.intersection(W).area / tr.area
            txt = f"{names[i]}\n{pop[i]:,} people\n{share:.0%} of area inside\n= {aw[i]:,.0f}"
        else:
            share = tr.intersection(W).intersection(res).area / tr.intersection(res).area
            txt = f"{names[i]}\n{pop[i]:,} people\n{share:.0%} of residential\nland inside = {dw[i]:,.0f}"
        ax.text(tr.centroid.x, -120, txt, ha="center", va="top", fontsize=9.5, color=NAVY)
    ax.set_xlim(-50, 3050); ax.set_ylim(-640, 2060); ax.set_aspect("equal"); ax.axis("off")
axs[0].set_title(f"Areal weighting: estimate {sum(aw):,.0f}", fontsize=12)
axs[1].set_title(f"Dasymetric weighting: estimate {sum(dw):,.0f}", fontsize=12)
fig.legend(handles=[Line2D([], [], color=PINE, lw=2.6, label="Target zone (watershed)"),
                    Patch(fc=DOGWOOD, ec="none", label="Tract area inside the zone"),
                    Patch(fc=SAND, ec=POPLAR, label="Residential land"),
                    Patch(fc="#FFC46E", ec=POPLAR, label="Residential land inside the zone"),
                    Line2D([], [], marker="o", ls="", color=BASIN, markersize=3, label=f"Person (simulated); {true_in:,} actually inside")],
           loc="lower center", ncol=3, frameon=False, fontsize=10, bbox_to_anchor=(0.5, -0.03))
save(fig, f"{OUT}/areal-weighting.png")


# 3. Proximity: buffers, Thiessen polygons, near ------------------------------
ext = box(0, 0, 10000, 8000)
gauges = []
while len(gauges) < 9:                       # rain gauges at least 1.8 km apart
    g = rng.uniform([600, 600], [9400, 7400])
    if all(np.hypot(*(g - h)) > 1800 for h in gauges):
        gauges.append(g)
gauges = np.array(gauges)
homes = np.column_stack([rng.uniform(200, 9800, 28), rng.uniform(200, 7800, 28)])
xs = np.linspace(0, 10000, 80)
stream = LineString(np.column_stack([xs, 4000 + 1300 * np.sin(xs / 1700) + 300 * np.sin(xs / 450)]))
fig, axs = plt.subplots(1, 3, figsize=(14, 4.4))
for ax in axs:
    draw(ax, ext, "white", ec=CORNER, lw=1, z=0)
    ax.set_xlim(-200, 10200); ax.set_ylim(-200, 8200); ax.set_aspect("equal"); ax.axis("off")
# (a) buffers
ax = axs[0]; ax.set_title("Buffers", fontsize=12)
draw(ax, stream.buffer(500).intersection(ext), DOGWOOD, ec=PINE, lw=1, alpha=0.8, z=1)
ax.plot(*stream.xy, color=BLUE, lw=2.2, zorder=3)
sch = [Point(2500, 1500), Point(3400, 1900), Point(7600, 6600)]
draw(ax, unary_union([s.buffer(1000, 64) for s in sch]), "none", ec=CLAY, lw=1.8, z=4)
for s in sch:
    draw(ax, s.buffer(1000, 64), "none", ec=CLAY, lw=0.8, ls=":", z=4)
    ax.scatter(s.x, s.y, marker="s", s=40, color=CLAY, zorder=5)
ax.text(5000, -150, "500 m around a stream; 1 km around schools,\ndissolved (solid) and not dissolved (dotted)", ha="center", va="top", fontsize=9)
# (b) Thiessen polygons
ax = axs[1]; ax.set_title("Thiessen (Voronoi) polygons", fontsize=12)
vor = shapely.voronoi_polygons(MultiPoint([Point(*g) for g in gauges]), extend_to=ext)
cols = [SAND, DOGWOOD, "#A9CDE8", GINKGO, FOG, "#E8C9DF", "#CDE7E6", "#F6D3B1", "#D8D3EC"]
for i, cell in enumerate(vor.geoms):
    draw(ax, cell.intersection(ext), cols[i % len(cols)], ec=NAVY, lw=1, z=1)
ax.scatter(gauges[:, 0], gauges[:, 1], marker="^", s=60, color=NAVY, zorder=4)
ax.text(5000, -150, "Every place is assigned to\nits nearest rain gauge", ha="center", va="top", fontsize=9)
# (c) near
ax = axs[2]; ax.set_title("Near: distance to the nearest gauge", fontsize=12)
dists = []
for h in homes:
    d = np.hypot(*(gauges - h).T); j = d.argmin(); dists.append(d[j])
    ax.plot([h[0], gauges[j, 0]], [h[1], gauges[j, 1]], color=BASIN, lw=0.9, zorder=2)
dists = np.array(dists)
sc = ax.scatter(homes[:, 0], homes[:, 1], c=dists / 1000, cmap="YlOrRd", vmin=0, vmax=dists.max() / 1000,
                s=34, edgecolor=NAVY, lw=0.6, zorder=3)
ax.scatter(gauges[:, 0], gauges[:, 1], marker="^", s=60, color=NAVY, zorder=4)
cb = fig.colorbar(sc, ax=ax, orientation="horizontal", shrink=0.7, pad=0.03); cb.set_label("NEAR_DIST to the nearest gauge (km)")
print("near distances km: min", round(dists.min() / 1000, 2), "max", round(dists.max() / 1000, 2))
save(fig, f"{OUT}/proximity.png")


# 4. Douglas-Peucker simplification -----------------------------------------
def dp_steps(xy, tol):
    """Return (kept indices, list of (i, j, k, dist)) recording each split."""
    keep, log = {0, len(xy) - 1}, []
    stack = [(0, len(xy) - 1)]
    while stack:
        i, j = stack.pop()
        if j <= i + 1:
            continue
        a, b = xy[i], xy[j]
        seg = b - a
        d = np.abs(seg[0] * (xy[i + 1:j, 1] - a[1]) - seg[1] * (xy[i + 1:j, 0] - a[0])) / np.hypot(*seg)
        k = i + 1 + int(d.argmax())
        log.append((i, j, k, d.max()))
        if d.max() > tol:
            keep.add(k); stack += [(k, j), (i, k)]
    return sorted(keep), log

short = np.array([[0, 0], [1, 1.6], [2, 1.35], [3, 2.9], [4, 2.2], [5, 2.6], [6, 0.7], [7, 1.0], [8, 0.2]], float) * [100, 100]
tol = 60
kept, log = dp_steps(short, tol)
fig = plt.figure(figsize=(13, 9))
gs = fig.add_gridspec(2, 3, height_ratios=[1, 1.6])
titles = ["Step 1: join the ends; the farthest\nvertex is beyond the tolerance, so keep it",
          "Step 2: repeat on each half", f"Result: {len(kept)} of {len(short)} vertices kept\n(tolerance {tol} m)"]
for s in range(3):
    ax = fig.add_subplot(gs[0, s])
    ax.plot(short[:, 0], short[:, 1], "-o", color=CORNER, mfc=CORNER, ms=5, lw=1.5, zorder=1)
    if s == 0:
        i, j, k, d = log[0]
        ax.plot(short[[i, j], 0], short[[i, j], 1], "--", color=CLAY, lw=1.6)
        a, b = short[i], short[j]; p = short[k]
        u = (b - a) / np.hypot(*(b - a)); foot = a + u * np.dot(p - a, u)
        ax.annotate("", xy=foot, xytext=p, arrowprops=dict(arrowstyle="<->", color=NAVY, lw=1.2))
        ax.text(p[0] + 15, (p[1] + foot[1]) / 2, f"{d:.0f} m > {tol} m", fontsize=9.5)
        ax.scatter(*p, s=60, color=PINE, zorder=3)
    elif s == 1:
        k0 = log[0][2]
        for (i, j) in [(0, k0), (k0, len(short) - 1)]:
            ax.plot(short[[i, j], 0], short[[i, j], 1], "--", color=CLAY, lw=1.6)
        ax.scatter(*short[k0], s=60, color=PINE, zorder=3)
    else:
        ax.plot(short[kept, 0], short[kept, 1], "-o", color=NAVY, ms=6, lw=2, zorder=2)
    ax.set_title(titles[s], fontsize=10.5); ax.set_aspect("equal"); ax.axis("off")
    ax.set_xlim(-30, 830); ax.set_ylim(-60, 330)
# a long, wiggly stream, 2 m vertex spacing
xs = np.arange(0, 4000, 2.0)
yy = 220 * np.sin(xs / 600) + 80 * np.sin(xs / 140 + 1) + 25 * np.sin(xs / 37) + np.cumsum(rng.normal(0, 0.8, len(xs)))
line = LineString(np.column_stack([xs, yy]))
ax = fig.add_subplot(gs[1, :])
for s, t in enumerate([5, 25, 100]):
    simp = line.simplify(t, preserve_topology=False)   # shapely's simplify is Douglas-Peucker
    off = -900 * s
    ax.plot(xs, yy + off, color=CORNER, lw=3, zorder=1)
    sx, sy = simp.xy
    ax.plot(sx, np.array(sy) + off, color=NAVY, lw=1.3, zorder=2)
    n0, n1 = len(line.coords), len(simp.coords)
    ax.text(-150, off, f"Tolerance {t} m\n{n1} of {n0:,} vertices\n{simp.length / line.length:.0%} of the length",
            ha="right", va="center", fontsize=10)
    print(f"DP tol {t}: {n1}/{n0} vertices, length {simp.length / line.length:.3f}")
ax.set_xlim(-1500, 4050); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("A 4 km stream with a vertex every 2 m, simplified with three tolerances", fontsize=10.5)
fig.legend(handles=[Line2D([], [], color=CORNER, lw=2.6, label="Original line"),
                    Line2D([], [], color=NAVY, lw=1.6, label="Simplified line"),
                    Line2D([], [], color=CLAY, ls="--", lw=1.6, label="Trial segment")],
           loc="lower center", ncol=3, frameon=False, fontsize=10, bbox_to_anchor=(0.5, 0.0))
print("DP short example kept", kept, [(i, j, k, round(d, 1)) for i, j, k, d in log])
save(fig, f"{OUT}/douglas-peucker.png")
