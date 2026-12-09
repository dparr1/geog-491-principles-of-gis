"""Diagrams for Chapter 17, Network Analysis and Accessibility (images/network-analysis/).

Run from the repository root:  python3 scripts/figures/network_analysis.py
Needs matplotlib and numpy. Networks and places are synthetic; travel times
come from Dijkstra's algorithm written here, and 2SFCA scores are computed.
"""
import os, sys, heapq
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle
from matplotlib.lines import Line2D

OUT = "images/network-analysis"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(17)

# 1. Network service area vs a straight-line buffer
n, sp = 31, 0.5                      # 31 x 31 nodes, 0.5 km apart (15 km square)
idx = lambda i, j: i * n + j
xy = np.array([(j * sp, i * sp) for i in range(n) for j in range(n)])
river_row = 9.5                      # river between rows 9 and 10 (y = 4.75 km)
bridges = {6, 24}
hwy_col = 15
adj = {k: [] for k in range(n * n)}
def link(a, b, kmh):
    d = np.hypot(*(xy[a] - xy[b]))
    t = d / kmh * 60
    adj[a].append((b, t)); adj[b].append((a, t))
for i in range(n):
    for j in range(n):
        if j + 1 < n and rng.random() > 0.12:
            link(idx(i, j), idx(i, j + 1), 40)
        if i + 1 < n:
            crosses = i == 9
            if crosses and j not in bridges and j != hwy_col:
                continue
            if j == hwy_col:
                link(idx(i, j), idx(i + 1, j), 90)
            elif rng.random() > 0.12 or crosses:
                link(idx(i, j), idx(i + 1, j), 40)
src = idx(20, 12)
tt = np.full(n * n, np.inf); tt[src] = 0; h = [(0, src)]
while h:
    t, a = heapq.heappop(h)
    if t > tt[a]:
        continue
    for b, w in adj[a]:
        if t + w < tt[b]:
            tt[b] = t + w; heapq.heappush(h, (tt[b], b))
pop = rng.gamma(2, 50, n * n)
radius = 5.0
inbuf = np.hypot(*(xy - xy[src]).T) <= radius
in10 = tt <= 10
print("pop within 10 min", round(pop[in10].sum() / pop.sum() * 100, 1), "% ; within 5 km buffer", round(pop[inbuf].sum() / pop.sum() * 100, 1), "%")
print("in buffer but over 10 min", int((inbuf & ~in10).sum()), "nodes; under 10 min outside buffer", int((~inbuf & in10).sum()))
fig, ax = plt.subplots(figsize=(7.6, 7.6))
for a in adj:
    for b, w in adj[a]:
        if a < b:
            fast = (a % n == hwy_col and b % n == hwy_col)
            ax.plot(*zip(xy[a], xy[b]), color=NAVY if fast else CORNER, lw=2.4 if fast else 0.9, zorder=1)
ax.axhspan(4.6, 4.9, color=BLUE, alpha=0.5, zorder=0)
bands = [(0, 5, PINE), (5, 10, DOGWOOD), (10, 15, GINKGO), (15, 1e9, FOG)]
for lo, hi, col in bands:
    m = (tt >= lo) & (tt < hi)
    ax.scatter(xy[m, 0], xy[m, 1], s=22, color=col, edgecolor=BASIN if col == FOG else "none", lw=0.4, zorder=2)
ax.add_patch(Circle(xy[src], radius, fill=False, ls="--", lw=2, edgecolor=CLAY, zorder=3))
ax.scatter(*xy[src], marker="P", s=260, color=CLAY, edgecolor="white", lw=1.2, zorder=4)
ax.text(1.2, 4.95, "River", color=NAVY, fontsize=10, va="bottom")
ax.set_xlim(-0.4, 15.4); ax.set_ylim(-0.4, 15.4); ax.set_aspect("equal"); ax.axis("off")
handles = [Line2D([], [], marker="o", ls="", color=c, markeredgecolor=BASIN if c == FOG else c, label=l, markersize=7)
           for c, l in [(PINE, "Under 5 minutes"), (DOGWOOD, "5 to 10 minutes"), (GINKGO, "10 to 15 minutes"), (FOG, "Over 15 minutes")]]
handles += [Line2D([], [], color=CLAY, ls="--", lw=2, label="5 km straight-line buffer"),
            Line2D([], [], color=NAVY, lw=2.4, label="Highway (90 km/h)"),
            Line2D([], [], marker="P", ls="", color=CLAY, markersize=11, label="Clinic")]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.0), ncol=3, frameon=False, fontsize=9.5)
save(fig, f"{OUT}/service-area.png")

# 2. Two-step floating catchment area
pts = np.vstack([rng.normal([4, 4], 1.5, (14, 2)), rng.normal([12, 10], 1.2, (10, 2)), rng.uniform(0, 16, (12, 2))])
pts = np.clip(pts, 0.3, 15.7)
P = np.round(rng.gamma(2.0, 1500, len(pts)), -1)
P[:14] *= 2.2
clin = np.array([[4.5, 4.5], [5.5, 2.8], [11.5, 10.5], [13.5, 3.0]])
S = np.array([6, 4, 3, 1])           # doctors
d0 = 4.0
D = np.hypot(*(pts[:, None, :] - clin[None, :, :]).transpose(2, 0, 1))
W = D <= d0
R = S / np.array([P[W[:, j]].sum() for j in range(len(clin))])
A = (W * R[None, :]).sum(1) * 10000  # doctors per 10,000 people
print("R per 10k", np.round(R * 10000, 2), "A range", A.min().round(2), A.max().round(2), "zero access", int((A == 0).sum()))
fig, ax = plt.subplots(figsize=(8.4, 7.2))
for j, (c, s) in enumerate(zip(clin, S)):
    ax.add_patch(Circle(c, d0, fill=True, facecolor=FOG, alpha=0.35, edgecolor=BASIN, ls="--", lw=1, zorder=0))
from matplotlib.colors import LinearSegmentedColormap
cm = LinearSegmentedColormap.from_list("acc", [SAND, POPLAR, BERRY, DUSK])
sc = ax.scatter(pts[:, 0], pts[:, 1], s=P / 60, c=A, cmap=cm, vmin=0, vmax=A.max(), edgecolor=NAVY, lw=0.6, zorder=2)
z = A == 0
ax.scatter(pts[z, 0], pts[z, 1], s=P[z] / 60, facecolor="white", edgecolor=NAVY, lw=0.8, zorder=3)
for j, (c, s) in enumerate(zip(clin, S)):
    ax.scatter(*c, marker="P", s=240, color=CLAY, edgecolor="white", lw=1.2, zorder=4)
    ax.text(c[0] + 0.35, c[1] + 0.3, f"{s} doctor{'' if s == 1 else 's'}\n{R[j]*10000:.1f} per 10,000", fontsize=9, color=NAVY, zorder=5,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.8, pad=1.5))
ax.set_xlim(0, 16); ax.set_ylim(0, 16); ax.set_aspect("equal"); ax.axis("off")
cb = fig.colorbar(sc, ax=ax, shrink=0.7, pad=0.02)
cb.set_label("Accessibility: doctors per 10,000 people")
ax.legend(handles=[Line2D([], [], marker="o", ls="", markerfacecolor="white", markeredgecolor=NAVY, markersize=9, label="No clinic within the catchment"),
                   Line2D([], [], marker="P", ls="", color=CLAY, markersize=11, label="Clinic, with its ratio from step 1")],
          loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=9.5)
save(fig, f"{OUT}/2sfca.png")
