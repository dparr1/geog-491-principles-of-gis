"""Diagrams for Chapter 8, Cost Distance Modeling (images/cost-distance/).

Run from the repository root:  python3 scripts/figures/cost_distance.py
Needs matplotlib and numpy. The landscape is synthetic. Accumulated cost,
back links, least-cost paths, corridors, and allocation come from Dijkstra's
algorithm on the raster, written here, with the same move costs as ArcGIS's
eight-direction cost distance: half the sum of the two cells' costs times the
cell size, times the square root of 2 for a diagonal move.
"""
import os, sys, heapq
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

OUT = "images/cost-distance"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(8)
n, cs = 120, 50.0                         # 120 x 120 cells of 50 m: a 6 km square
yy, xx = np.mgrid[0:n, 0:n]

def smooth_field(beta=3.0):
    kx = np.fft.fftfreq(n)[:, None]; ky = np.fft.fftfreq(n)[None, :]
    k = np.hypot(kx, ky); k[0, 0] = 1
    f = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) / k ** (beta / 2)).real
    return (f - f.min()) / (f.max() - f.min())

# Terrain, land cover, a river with one bridge, and a road
elev = 120 + 70 * smooth_field(3.4)                               # meters
gy, gx = np.gradient(elev, cs)
slope = np.hypot(gx, gy) * 100                                    # percent rise
lc_f = smooth_field(2.8)
lc = np.where(lc_f < 0.40, 1, np.where(lc_f < 0.70, 2, 3))         # 1 field, 2 forest, 3 developed
lc[(xx > 78) & (yy > 70) & (lc_f > 0.5)] = 3
river_x = 60 + 6 * np.sin(yy / 14.0)
river = np.abs(xx - river_x) < 1.6
bridge = river & (np.abs(yy - 95) <= 1)
road = (np.abs(yy - (95 + 0.12 * (xx - 60))) < 0.8) & ~river
road |= bridge
lc_cost = np.choose(lc - 1, [1.0, 2.0, 6.0])
cost = lc_cost * (1 + slope / 10)                                 # steeper land costs more
cost[road] = 0.6
cost[river & ~bridge] = np.nan                                    # NoData: a barrier

STEPS = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]

def accumulate(cost, sources):
    """Dijkstra on a raster. sources: list of (row, col). Returns accumulated
    cost, back link (flat index of the previous cell), and allocation."""
    h, w = cost.shape
    acc = np.full(h * w, np.inf); back = np.full(h * w, -1); alloc = np.full(h * w, -1)
    c = cost.ravel(); heap = []
    for s, (r, q) in enumerate(sources):
        i = r * w + q; acc[i] = 0; alloc[i] = s; heapq.heappush(heap, (0.0, i))
    while heap:
        d, i = heapq.heappop(heap)
        if d > acc[i]:
            continue
        r, q = divmod(i, w)
        for dr, dq in STEPS:
            r2, q2 = r + dr, q + dq
            if 0 <= r2 < h and 0 <= q2 < w:
                j = r2 * w + q2
                if np.isnan(c[j]):
                    continue
                step = cs * (c[i] + c[j]) / 2 * (1.414214 if dr and dq else 1.0)
                if d + step < acc[j]:
                    acc[j] = d + step; back[j] = i; alloc[j] = alloc[i]
                    heapq.heappush(heap, (acc[j], j))
    return acc.reshape(h, w), back, alloc.reshape(h, w)

def trace(back, dest):
    i = dest[0] * n + dest[1]; path = [i]
    while back[i] >= 0:
        i = back[i]; path.append(i)
    rc = np.array([divmod(k, n) for k in path])
    return rc[:, 1], rc[:, 0]                                     # x (col), y (row)

def path_length(x, y):
    return float(np.hypot(np.diff(x), np.diff(y)).sum() * cs)

A, B = (28, 12), (75, 108)                                        # (row, col): west and east
accA, backA, _ = accumulate(cost, [A])
px, py = trace(backA, B)
euc = np.hypot(xx - A[1], yy - A[0]) * cs
straight = np.hypot(B[1] - A[1], B[0] - A[0]) * cs
lcp_len = path_length(px, py)
print(f"straight line {straight:.0f} m; least-cost path {lcp_len:.0f} m (detour index {lcp_len / straight:.2f}); "
      f"accumulated cost at B {accA[B]:.0f}; path cells on road {road[py, px].mean():.0%}")

# Straight-line accumulated cost along the straight line, for comparison
t = np.linspace(0, 1, 400)
sx = A[1] + t * (B[1] - A[1]); sy = A[0] + t * (B[0] - A[0])
cells = np.unique(np.c_[np.round(sy).astype(int), np.round(sx).astype(int)], axis=0)
print("straight line crosses the river away from the bridge:", bool(np.any(river[cells[:, 0], cells[:, 1]] & ~bridge[cells[:, 0], cells[:, 1]])))

def base_map(ax):
    ax.imshow(np.where(river & ~bridge, 1, np.nan), cmap=ListedColormap([BLUE]), origin="upper", zorder=3)
    ax.set_xlim(-0.5, n - 0.5); ax.set_ylim(n - 0.5, -0.5); ax.set_aspect("equal")
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_color(CORNER)

def road_line(ax):
    ax.imshow(np.where(road, 1, np.nan), cmap=ListedColormap([NAVY]), origin="upper", zorder=4)

def ends(ax):
    for (r, q), lab in [(A, "A"), (B, "B")]:
        ax.scatter(q, r, marker="o", s=90, color=CLAY, edgecolor="white", lw=1.4, zorder=6)
        ax.text(q + 2.5, r - 2.5, lab, fontsize=11, fontweight="bold", color=NAVY, zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))

# 1. Cost surface, Euclidean distance, accumulated cost with the least-cost path
fig, axs = plt.subplots(1, 3, figsize=(13.2, 5.0))
cm_cost = LinearSegmentedColormap.from_list("cost", [SAND, POPLAR, BERRY, DUSK])
im = axs[0].imshow(cost, cmap=cm_cost, vmin=0, vmax=np.nanpercentile(cost, 98), origin="upper")
axs[0].imshow(np.where(road, 1, np.nan), cmap=ListedColormap([NAVY]), origin="upper", zorder=4)
base_map(axs[0]); ends(axs[0])
axs[0].set_title("Cost surface")
cb = fig.colorbar(im, ax=axs[0], orientation="horizontal", fraction=0.05, pad=0.04)
cb.set_label("Cost per meter (relative)")

cm_dist = LinearSegmentedColormap.from_list("dist", ["#F4F8FB", BLUE, NAVY])
im = axs[1].imshow(euc / 1000, cmap=cm_dist, origin="upper")
axs[1].contour(euc / 1000, levels=np.arange(1, 8), colors="white", linewidths=0.7)
axs[1].plot([A[1], B[1]], [A[0], B[0]], color=CLAY, lw=2.2, ls="--", zorder=5)
road_line(axs[1]); base_map(axs[1]); ends(axs[1])
axs[1].set_title("Euclidean distance from A")
cb = fig.colorbar(im, ax=axs[1], orientation="horizontal", fraction=0.05, pad=0.04)
cb.set_label("Straight-line distance (km)")

cm_acc = LinearSegmentedColormap.from_list("acc", ["#F3FAF6", DOGWOOD, PINE, NAVY])
accm = np.where(np.isfinite(accA), accA, np.nan) / 1000
im = axs[2].imshow(accm, cmap=cm_acc, origin="upper", vmax=np.nanpercentile(accm, 99))
axs[2].contour(accm, levels=np.linspace(2, np.nanpercentile(accm, 99), 9), colors="white", linewidths=0.7)
axs[2].plot([A[1], B[1]], [A[0], B[0]], color=CLAY, lw=1.6, ls="--", zorder=5)
axs[2].plot(px, py, color=CLAY, lw=2.6, zorder=5)
road_line(axs[2]); base_map(axs[2]); ends(axs[2])
axs[2].set_title("Accumulated cost from A")
cb = fig.colorbar(im, ax=axs[2], orientation="horizontal", fraction=0.05, pad=0.04)
cb.set_label("Accumulated cost (thousands)")
fig.legend(handles=[Line2D([], [], color=CLAY, lw=2.6, label="Least-cost path"),
                    Line2D([], [], color=CLAY, lw=2, ls="--", label="Straight line"),
                    Patch(color=BLUE, label="River (barrier)"),
                    Line2D([], [], color=NAVY, lw=2, label="Road and bridge")],
           loc="lower center", ncol=4, frameon=False, bbox_to_anchor=(0.5, -0.06), fontsize=10)
save(fig, f"{OUT}/accumulated-cost.png")

# 2. Least-cost corridor: the sum of the accumulated costs from A and from B
accB, backB, _ = accumulate(cost, [B])
corr = accA + accB
best = np.nanmin(corr[np.isfinite(corr)])
pct = (corr - best) / best * 100
band = np.full(cost.shape, np.nan)
for k, lim in enumerate([2, 5, 10]):
    band[np.isnan(band) & (pct <= lim)] = k
areas = [(np.nansum(pct <= lim) * cs * cs / 1e4) for lim in (2, 5, 10)]
print("corridor minimum", round(best), "= accumulated cost at B", round(accA[B]),
      "; area within 2/5/10% of best (ha):", [round(a) for a in areas])
fig, ax = plt.subplots(figsize=(7.2, 7.0))
hs = (elev - elev.min()) / np.ptp(elev)
ax.imshow(hs, cmap="Greys", alpha=0.25, origin="upper")
ax.imshow(band, cmap=ListedColormap([PINE, DOGWOOD, GINKGO]), vmin=-0.5, vmax=2.5, origin="upper", alpha=0.9)
ax.imshow(np.where(road, 1, np.nan), cmap=ListedColormap([NAVY]), origin="upper", zorder=4)
ax.plot(px, py, color=CLAY, lw=2.2, zorder=5)
base_map(ax); ends(ax)
ax.legend(handles=[Patch(color=PINE, label=f"Within 2% of the best ({areas[0]:.0f} ha)"),
                   Patch(color=DOGWOOD, label=f"2 to 5% ({areas[1]:.0f} ha in all)"),
                   Patch(color=GINKGO, label=f"5 to 10% ({areas[2]:.0f} ha in all)"),
                   Line2D([], [], color=CLAY, lw=2.2, label="Least-cost path"),
                   Patch(color=BLUE, label="River (barrier)"),
                   Line2D([], [], color=NAVY, lw=2, label="Road and bridge")],
          loc="upper center", bbox_to_anchor=(0.5, -0.01), ncol=2, frameon=False, fontsize=9.5)
save(fig, f"{OUT}/corridor.png")

# 3. Tobler's hiking function: walking speed and time by slope
S = np.linspace(-0.40, 0.40, 401)                                # rise over run
speed = 6 * np.exp(-3.5 * np.abs(S + 0.05))                      # km/h
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.6, 4.4))
a1.plot(S * 100, speed, color=PINE, lw=2.6)
a1.axvline(0, color=CORNER, lw=1); a1.axvline(-5, color=CLAY, lw=1, ls="--")
a1.annotate("Fastest: 6 km/h\non a 5% downhill", xy=(-5, 6), xytext=(-37, 5.6), fontsize=10, color=NAVY,
            arrowprops=dict(arrowstyle="->", color=NAVY))
a1.annotate(f"Flat ground: {6*np.exp(-0.175):.2f} km/h", xy=(0, 6 * np.exp(-0.175)), xytext=(8, 5.3), fontsize=10, color=NAVY,
            arrowprops=dict(arrowstyle="->", color=NAVY))
a1.set_xlabel("Slope in the direction of travel (%)   downhill < 0 < uphill")
a1.set_ylabel("Walking speed (km/h)"); a1.set_ylim(0, 6.6); a1.set_xlim(-40, 40)
a1.set_title("Tobler's hiking function")
for s in ("top", "right"):
    a1.spines[s].set_visible(False)
grades = np.array([0, 5, 10, 20, 30])
up = 60 / (6 * np.exp(-3.5 * np.abs(grades / 100 + 0.05)))
down = 60 / (6 * np.exp(-3.5 * np.abs(-grades / 100 + 0.05)))
x = np.arange(len(grades)); w = 0.38
b1 = a2.bar(x - w / 2, up, w, color=POPLAR, label="Uphill")
b2 = a2.bar(x + w / 2, down, w, color=BLUE, label="Downhill")
for bars in (b1, b2):
    for b in bars:
        a2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6, f"{b.get_height():.0f}", ha="center", fontsize=9, color=NAVY)
a2.set_xticks(x, [f"{g}%" for g in grades]); a2.set_xlabel("Grade")
a2.set_ylabel("Minutes to walk 1 km"); a2.set_title("The same slope, two directions")
a2.legend(frameon=False)
for s in ("top", "right"):
    a2.spines[s].set_visible(False)
print("minutes per km up/down at 10%:", up[2].round(1), down[2].round(1), "; at 20%:", up[3].round(1), down[3].round(1))
save(fig, f"{OUT}/tobler-hiking.png")

# 4. Allocation: nearest by straight line vs cheapest by cost
src = [(20, 25), (100, 30), (55, 105)]
euc_alloc = np.argmin(np.stack([np.hypot(xx - q, yy - r) for r, q in src]), axis=0)
_, _, cost_alloc = accumulate(cost, src)
valid = cost_alloc >= 0
changed = (euc_alloc != cost_alloc) & valid
print("cells allocated differently:", f"{changed.sum() / valid.sum():.0%}")
cols = [DOGWOOD, GINKGO, "#BBD7EE"]
fig, axs = plt.subplots(1, 2, figsize=(11.4, 5.8))
for ax, al, title in [(axs[0], euc_alloc, "Euclidean allocation"), (axs[1], cost_alloc, "Cost allocation")]:
    show = np.where(al >= 0, al, np.nan).astype(float)
    ax.imshow(show, cmap=ListedColormap(cols), vmin=-0.5, vmax=2.5, origin="upper")
    ax.contour(np.where(al >= 0, al, -1), levels=[0.5, 1.5], colors=NAVY, linewidths=1.2)
    ax.imshow(np.where(road, 1, np.nan), cmap=ListedColormap([NAVY]), origin="upper", zorder=4)
    base_map(ax)
    for k, (r, q) in enumerate(src):
        ax.scatter(q, r, marker="P", s=230, color=CLAY, edgecolor="white", lw=1.2, zorder=6)
        ax.text(q + 3, r - 3, "123"[k], fontsize=11, fontweight="bold", color=NAVY, zorder=7,
                bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1))
    ax.set_title(title)
axs[1].imshow(np.where(changed, 1, np.nan), cmap=ListedColormap([NAVY]), alpha=0.18, origin="upper", zorder=2)
fig.legend(handles=[Patch(color=c, label=f"Served by station {k + 1}") for k, c in enumerate(cols)] +
                   [Patch(color=NAVY, alpha=0.25, label="Allocated differently"),
                    Patch(color=BLUE, label="River (barrier)")],
           loc="lower center", ncol=5, frameon=False, bbox_to_anchor=(0.5, 0.04), fontsize=9.5)
save(fig, f"{OUT}/allocation.png")
