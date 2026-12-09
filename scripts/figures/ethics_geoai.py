"""Diagrams for Chapter 20, Ethics, Privacy, and Critical GIS (images/ethics-geoai/).

Run from the repository root:  python3 scripts/figures/ethics_geoai.py
Needs matplotlib and numpy. Addresses, cases, graded areas, and tracts are all
synthetic; re-identification rates, k, and accuracy measures are computed here.
The graded areas in figure 3 are a made-up city, not a real HOLC map.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Patch, Polygon as MplPolygon
from matplotlib.lines import Line2D
from shapely.geometry import Polygon as ShPolygon

OUT = "images/ethics-geoai"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20)

# 1. Donut geomasking and re-identification
# Addresses: a suburban street grid, houses every 30 m along streets 120 m apart, plus rural scatter
houses = []
for sy in np.arange(0, 1500, 120):
    for x in np.arange(0, 1500, 30):
        houses.append((x + rng.normal(0, 3), sy + 12 + rng.normal(0, 3)))
        houses.append((x + rng.normal(0, 3), sy - 12 + rng.normal(0, 3)))
H = np.array(houses)
H = H[rng.random(len(H)) < 0.8]
cases = H[rng.choice(len(H), 300, replace=False)]
cases = cases[(cases[:, 0] > 300) & (cases[:, 0] < 1200) & (cases[:, 1] > 300) & (cases[:, 1] < 1200)]

def mask(pts, rmin, rmax):
    ang = rng.uniform(0, 2 * np.pi, len(pts))
    rad = np.sqrt(rng.uniform(rmin ** 2, rmax ** 2, len(pts)))   # uniform over the donut's area
    return pts + np.c_[np.cos(ang), np.sin(ang)] * rad[:, None]

maxes = [10, 25, 50, 100, 150, 200, 300]
reid_rand, reid_donut, kmed = [], [], []
for m in maxes:
    for rmin, store in [(0, reid_rand), (m / 5, reid_donut)]:
        hits = []
        for rep in range(20):
            mp = mask(cases, rmin, m)
            d = np.hypot(*(mp[:, None, :] - H[None, :, :]).transpose(2, 0, 1))
            nearest = H[d.argmin(1)]
            hits.append(np.mean(np.hypot(*(nearest - cases).T) < 1e-6))
        store.append(np.mean(hits) * 100)
    dd = np.hypot(*(cases[:, None, :] - H[None, :, :]).transpose(2, 0, 1))
    kmed.append(int(np.median((dd <= m).sum(1))))
print("max", maxes); print("random %", np.round(reid_rand, 1)); print("donut %", np.round(reid_donut, 1)); print("median k", kmed)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.4), gridspec_kw=dict(width_ratios=[1, 1.15]))
c0 = cases[np.argmin(np.hypot(*(cases - [750, 750]).T))]
win = 330
sel = (np.abs(H[:, 0] - c0[0]) < win) & (np.abs(H[:, 1] - c0[1]) < win)
for sy in np.arange(0, 1500, 120):
    a1.axhline(sy, color=CORNER, lw=3, zorder=0)
a1.scatter(H[sel, 0], H[sel, 1], marker="s", s=22, color=BASIN, alpha=0.55, lw=0, zorder=1)
rmin, rmax = 50, 250
a1.add_patch(Circle(c0, rmax, facecolor=DOGWOOD, alpha=0.35, edgecolor=PINE, lw=1.5, zorder=2))
a1.add_patch(Circle(c0, rmin, facecolor="white", edgecolor=PINE, lw=1.5, zorder=3))
ang = 0.9
mp0 = c0 + 170 * np.array([np.cos(ang), np.sin(ang)])
a1.annotate("", xy=mp0, xytext=c0, arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.4), zorder=5)
a1.scatter(*c0, s=110, color=CLAY, edgecolor="white", lw=1.2, zorder=6)
a1.scatter(*mp0, s=110, marker="D", color=NAVY, edgecolor="white", lw=1.2, zorder=6)
k = int(((np.hypot(*(H - c0).T) <= rmax)).sum())
a1.text(c0[0] - rmin * 0.15, c0[1] - rmin - 18, "50 m", ha="center", va="top", fontsize=9, color=PINE, zorder=7,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
a1.text(c0[0], c0[1] - rmax - 12, "250 m", ha="center", va="top", fontsize=9, color=PINE, zorder=7,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
a1.set_xlim(c0[0] - win, c0[0] + win); a1.set_ylim(c0[1] - win, c0[1] + win); a1.set_aspect("equal"); a1.axis("off")
a1.set_title(f"Donut mask: {k} addresses within 250 m", fontsize=11, color=NAVY)
a1.legend(handles=[Line2D([], [], marker="o", ls="", color=CLAY, markersize=9, label="True location"),
                   Line2D([], [], marker="D", ls="", color=NAVY, markersize=8, label="Masked location"),
                   Line2D([], [], marker="s", ls="", color=BASIN, alpha=0.55, markersize=6, label="Other addresses"),
                   Patch(facecolor=DOGWOOD, alpha=0.6, edgecolor=PINE, label="Area the mask can land in")],
          loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=9)
a2.plot(maxes, reid_rand, "-o", color=CLAY, lw=2, label="Random displacement (0 to the maximum)")
a2.plot(maxes, reid_donut, "-o", color=PINE, lw=2, label="Donut (a fifth of the maximum to the maximum)")
a2.set_xlabel("Maximum displacement (m)"); a2.set_ylabel("Cases whose nearest address is the true one (%)")
a2.set_ylim(0, 100); a2.grid(color=FOG); a2.legend(frameon=False, fontsize=9, loc="upper right")
for m, kk in zip(maxes, kmed):
    if m in (50, 100, 200):
        y = reid_rand[maxes.index(m)]
        a2.annotate(f"about {kk} addresses\nwithin {m} m", (m, y), xytext=(m + 10, y + 14), fontsize=8.5, color=BASIN,
                    arrowprops=dict(arrowstyle="-", color=BASIN, lw=0.6))
for s in ("top", "right"):
    a2.spines[s].set_visible(False)
fig.subplots_adjust(left=0.01, right=0.98, top=0.92, bottom=0.22, wspace=0.18)
save(fig, f"{OUT}/geomasking.png")

# 2. The privacy and accuracy trade-off in a town and its countryside
rng2 = np.random.default_rng(2020)
town = []
for sy in np.arange(0, 1200, 120):                    # town: streets 120 m apart, a house every 30 m
    for x in np.arange(0, 1500, 30):
        for side in (-12, 12):
            if rng2.random() < 0.8:
                town.append((x + rng2.normal(0, 3), sy + side + rng2.normal(0, 3)))
town = np.array(town)
rural = []
while len(rural) < 400:                                 # countryside: homes scattered over 8 km x 8 km, outside town
    p = rng2.uniform(-3250, 4750, 2)
    if not (-300 < p[0] < 1800 and -300 < p[1] < 1500):
        rural.append(p)
rural = np.array(rural)
A2 = np.vstack([town, rural])
ct = town[rng2.choice(len(town), 120, replace=False)]
cr = rural[rng2.choice(len(rural), 60, replace=False)]

def hits_and_cells(cases_, m):
    hit, same = [], []
    for rep in range(20):
        mp = mask(cases_, m / 5, m)
        d = np.hypot(*(mp[:, None, :] - A2[None, :, :]).transpose(2, 0, 1))
        hit.append(np.mean(np.hypot(*(A2[d.argmin(1)] - cases_).T) < 1e-6))
        same.append(np.mean(np.all(np.floor(mp / 500) == np.floor(cases_ / 500), axis=1)))
    return 100 * np.mean(hit), 100 * np.mean(same)

maxes2 = [25, 50, 100, 250, 500, 1000, 2000]
res = {"town": [], "rural": []}
kk = {"town": [], "rural": []}
for m in maxes2:
    for name, cc in (("town", ct), ("rural", cr)):
        res[name].append(hits_and_cells(cc, m))
        dd = np.hypot(*(cc[:, None, :] - A2[None, :, :]).transpose(2, 0, 1))
        kk[name].append(float(np.median((dd <= m).sum(1))))
for name in res:
    print(name, "reid %", [round(h, 1) for h, s in res[name]], "same cell %", [round(s, 1) for h, s in res[name]],
          "median k", kk[name])

fig, (c1, c2) = plt.subplots(1, 2, figsize=(12, 5.0))
for name, col in (("town", NAVY), ("rural", POPLAR)):
    c1.plot(maxes2, [h for h, s in res[name]], "-o", color=col, lw=2, label=f"Re-identified, {name} cases")
    c1.plot(maxes2, [s for h, s in res[name]], "--s", color=col, lw=1.6, alpha=0.8, label=f"Still in its 500 m cell, {name} cases")
c1.set_xscale("log"); c1.set_xticks(maxes2); c1.set_xticklabels([str(m) for m in maxes2])
c1.set_xlabel("Maximum displacement of a donut mask (m)"); c1.set_ylabel("Percent of cases")
c1.set_ylim(0, 100); c1.grid(color=FOG); c1.legend(frameon=False, fontsize=8.5, loc="upper right")
c1.set_title("Privacy rises as accuracy falls", fontsize=11, color=NAVY)
for name, col in (("town", NAVY), ("rural", POPLAR)):
    c2.plot(maxes2, kk[name], "-o", color=col, lw=2, label=f"{name.capitalize()} cases")
c2.axhline(20, color=CLAY, lw=1.2, ls=":")
c2.text(27, 23, "k = 20", color=CLAY, fontsize=9)
c2.set_xscale("log"); c2.set_yscale("log"); c2.set_xticks(maxes2); c2.set_xticklabels([str(m) for m in maxes2])
yt = [1, 2, 5, 10, 20, 50, 100, 200, 500, 1000]
c2.set_yticks(yt); c2.set_yticklabels([str(v) for v in yt]); c2.minorticks_off()
c2.set_xticks(maxes2); c2.set_xticklabels([str(m) for m in maxes2])
c2.set_xlabel("Maximum displacement (m)"); c2.set_ylabel("Median k: addresses within the maximum")
c2.grid(color=FOG, which="both"); c2.legend(frameon=False, fontsize=9, loc="upper left")
c2.set_title("The same distance protects rural cases less", fontsize=11, color=NAVY)
for a in (c1, c2):
    for s in ("top", "right"):
        a.spines[s].set_visible(False)
fig.subplots_adjust(left=0.07, right=0.98, top=0.9, bottom=0.13, wspace=0.25)
save(fig, f"{OUT}/privacy-accuracy.png")

# 3. Overlaying graded areas with tracts: the units don't line up (a made-up city)
rng3 = np.random.default_rng(1937)
nx, ny = 7, 5
gx = np.linspace(0, 14, nx + 1); gy = np.linspace(0, 10, ny + 1)
V = np.array([[(x + (rng3.uniform(-0.6, 0.6) if 0 < i < nx else 0), y + (rng3.uniform(-0.5, 0.5) if 0 < j < ny else 0))
               for i, x in enumerate(gx)] for j, y in enumerate(gy)])
rail_y = 4.2                                            # a rail line through the made-up city
grade_col = {"A": "#76A865", "B": "#7CB5BD", "C": "#E3D64B", "D": "#D9838D"}
fig, ax = plt.subplots(figsize=(9.5, 6.6))
counts = {}
cells = []
for j in range(ny):
    for i in range(nx):
        poly = [V[j, i], V[j, i + 1], V[j + 1, i + 1], V[j + 1, i]]
        cx = np.mean([p[0] for p in poly]); cy = np.mean([p[1] for p in poly])
        dist = abs(cy - rail_y) + 0.25 * abs(cx - 6)
        g = "D" if dist < 1.6 else "C" if dist < 3.2 else "B" if dist < 4.6 else "A"
        if rng3.random() < 0.15:
            g = {"A": "B", "B": "C", "C": "B", "D": "C"}[g]
        counts[g] = counts.get(g, 0) + 1
        cells.append((ShPolygon(poly), g))
        ax.add_patch(MplPolygon(poly, closed=True, facecolor=grade_col[g], edgecolor="white", lw=1.2, alpha=0.9))
        ax.text(cx, cy, g, ha="center", va="center", fontsize=9, color=NAVY, alpha=0.7)
# tracts: a coarser, shifted partition with wavy edges
tx = [-0.5, 2.6, 5.6, 9.6, 14.5]; ty = [-0.5, 3.4, 7.0, 10.5]
fxv = lambda x0, y: x0 + 0.35 * np.sin(y * 0.9 + x0)
fyh = lambda y0, x: y0 + 0.3 * np.sin(x * 0.8 + y0)
for x in tx[1:-1]:
    yy = np.linspace(-0.5, 10.5, 50)
    ax.plot(fxv(x, yy), yy, color=NAVY, lw=2.4, ls=(0, (5, 2)))
for y in ty[1:-1]:
    xx = np.linspace(-0.5, 14.5, 60)
    ax.plot(xx, fyh(y, xx), color=NAVY, lw=2.4, ls=(0, (5, 2)))
ax.plot([-0.5, 14.5], [rail_y, rail_y], color=BASIN, lw=3)
ax.plot([-0.5, 14.5], [rail_y, rail_y], color="white", lw=1.2, ls=(0, (2, 2)))
ax.text(14.4, rail_y + 0.12, "rail line", ha="right", va="bottom", fontsize=9, color=BASIN)
# assign a fine grid of sample points to tracts (using the drawn wavy boundaries) and to graded cells
from shapely import contains_xy
GX, GY = np.meshgrid(np.arange(0.02, 14, 0.04), np.arange(0.02, 10, 0.04))
sx, sy = GX.ravel(), GY.ravel()
ta = sum((sx > fxv(x, sy)).astype(int) for x in tx[1:-1])
tb = sum((sy > fyh(y, sx)).astype(int) for y in ty[1:-1])
tid = ta * 10 + tb
gid = np.full(sx.shape, "", dtype=object)
for poly, g in cells:
    gid[contains_xy(poly, sx, sy)] = g
tract_grades = {t: {g for g in set(gid[tid == t]) if g and np.sum((tid == t) & (gid == g)) > 300} for t in set(tid)}
best = max(tract_grades, key=lambda t: ("D" in tract_grades[t], len(tract_grades[t])))
gs = sorted(tract_grades[best])
print("tract with most grades", best, gs)
bx, by = sx[tid == best].mean(), sy[tid == best].mean()
M = np.pad((tid == best).reshape(GX.shape).astype(float), 1)
PX, PY = np.meshgrid(np.r_[0.0, GX[0], 14.0], np.r_[0.0, GY[:, 0], 10.0])
ax.contour(PX, PY, M, levels=[0.5], colors=[CLAY], linewidths=3)
ax.annotate("One tract (outlined in red), one\nmodeled health value, spread over\nareas of grades " + ", ".join(gs[:-1]) + (", and " if len(gs) > 2 else " and ") + gs[-1],
            xy=(bx + 1.2, by - 0.6), xytext=(15.0, 0.3), fontsize=9.5, color=NAVY, ha="left",
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=1))
dt = {t for t in set(tid[gid == "D"]) if np.sum((tid == t) & (gid == "D")) > 300}
print("tracts touching the D areas", len(dt))
dx_, dy_ = sx[gid == "D"].mean(), sy[gid == "D"].mean()
ax.annotate(f"The D areas fall in\n{len(dt)} different tracts", xy=(dx_ + 1.0, dy_ + 0.6), xytext=(15.0, 6.0),
            fontsize=9.5, color=NAVY, ha="left", arrowprops=dict(arrowstyle="->", color=NAVY, lw=1))
ax.set_xlim(-0.6, 14.6); ax.set_ylim(-0.6, 10.6); ax.set_aspect("equal"); ax.axis("off")
ax.legend(handles=[Patch(facecolor=grade_col[g], label=f"Grade {g}") for g in "ABCD"] +
          [Line2D([], [], color=NAVY, lw=2.4, ls=(0, (5, 2)), label="Present-day tract boundary")],
          loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=5, frameon=False, fontsize=9)
ax.set_title("A made-up city: graded areas and today's tracts don't line up", fontsize=11, color=NAVY)
print("grade counts", counts)
fig.subplots_adjust(left=0.01, right=0.72, top=0.94, bottom=0.08)
save(fig, f"{OUT}/overlay-mismatch.png")
