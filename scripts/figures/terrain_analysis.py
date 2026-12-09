"""Diagrams for Chapter 9, Terrain and Surface Analysis (images/terrain-analysis/).

Run from the repository root:  python3 scripts/figures/terrain_analysis.py
Needs matplotlib and numpy. Terrain and lidar points are synthetic; every
statistic is computed here. Figures 2 to 5 reuse the code of the old Rasters
and Terrain and Hydrologic Modeling chapters, with a priority-flood fill and
D8 flow routing written here.
"""
import os, sys, heapq
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.colors import LinearSegmentedColormap, LightSource
from matplotlib.lines import Line2D

OUT = "images/terrain-analysis"
os.makedirs(OUT, exist_ok=True)

# 1. A lidar cross-section: classified points, the DEM from ground returns,
#    and the DSM from the highest return in each 1 m bin
rng = np.random.default_rng(9)
L = 240.0
gx = np.linspace(0, L, 2401)
ground = 112 + 6 * np.exp(-((gx - 20) / 60) ** 2) + 0.012 * gx + 0.6 * np.sin(gx / 9)
chan = (gx > 148) & (gx < 162)
ground = np.where(chan, ground - 2.2 * np.sin(np.pi * (gx - 148) / 14), ground)
water_level = float(np.interp(148, gx, ground)) - 0.9
def gz(x):
    return np.interp(x, gx, ground)
pts = []  # (x, z, class)
# trees: crowns as ellipses of returns, with a few ground returns beneath
trees = [(30, 17, 6), (44, 21, 7), (58, 15, 5.5), (72, 19, 6.5), (190, 18, 6), (206, 22, 7), (222, 16, 5.5)]
for tx, th, cr in trees:
    k = rng.poisson(55)
    ang = rng.uniform(0, np.pi, k)
    rad = cr * np.sqrt(rng.uniform(0.15, 1, k))
    x = tx + rad * np.cos(ang); z = gz(tx) + th - cr * 0.55 + rad * np.sin(ang) * 0.75
    for xi, zi in zip(x, z):
        h = zi - gz(xi)
        pts.append((xi, zi, 5 if h > 5 else (4 if h > 2 else 3)))
    trunk = rng.uniform(tx - 0.6, tx + 0.6, 4)
    for xi in trunk:
        pts.append((xi, gz(xi) + rng.uniform(1, th - cr), 4))
# shrubs
for sx in np.r_[rng.uniform(86, 97, 4), rng.uniform(128, 144, 5)]:
    for xi in sx + rng.normal(0, 0.8, 6):
        pts.append((xi, gz(xi) + rng.uniform(0.3, 1.6), 3))
# a building with a flat roof
bx0, bx1, roof = 100.0, 124.0, float(gz(100)) + 7.5
for xi in np.arange(bx0 + 0.3, bx1, 0.7):
    pts.append((xi + rng.normal(0, 0.1), roof + rng.normal(0, 0.05), 6))
# ground returns: dense in the open, sparse under canopy, none under the roof or on water
for xi in np.arange(0.2, L, 0.5):
    if bx0 <= xi <= bx1 or chan[np.searchsorted(gx, xi) - 1]:
        continue
    under = any(abs(xi - tx) < cr for tx, th, cr in trees)
    if under and rng.uniform() > 0.3:
        continue
    pts.append((xi + rng.normal(0, 0.1), gz(xi) + rng.normal(0, 0.04), 2))
# water returns are few and noisy
for xi in rng.uniform(149, 161, 6):
    pts.append((xi, water_level + rng.normal(0, 0.08), 9))
# two noise points
pts.append((83.0, float(gz(83)) - 4.5, 7)); pts.append((171.0, float(gz(171)) + 24, 18))
P = np.array(pts)
cls = P[:, 2].astype(int)
counts = {c: int((cls == c).sum()) for c in sorted(set(cls))}
print("lidar points by class", counts, "total", len(P))
# DEM: linear interpolation of ground points, with the water surface flattened
g = P[cls == 2]; g = g[np.argsort(g[:, 0])]
xs = np.arange(0, L + 0.01, 1.0)
dem_line = np.interp(xs, g[:, 0], g[:, 1])
inch = (xs > 148) & (xs < 162)
dem_line[inch] = water_level
# DSM: highest non-noise return in each 1 m bin, gaps filled from neighbors
ok = (cls != 7) & (cls != 18)
dsm_line = np.full(xs.size, np.nan)
b = np.clip(np.round(P[ok, 0]).astype(int), 0, xs.size - 1)
for i, z in zip(b, P[ok, 1]):
    if np.isnan(dsm_line[i]) or z > dsm_line[i]:
        dsm_line[i] = z
good = ~np.isnan(dsm_line)
dsm_line = np.interp(xs, xs[good], dsm_line[good])
dsm_line = np.maximum(dsm_line, dem_line)
print("max height above DEM %.1f m" % float((dsm_line - dem_line).max()))
CLS = {2: ("2 Ground", BASIN), 3: ("3 Low vegetation", DOGWOOD), 4: ("4 Medium vegetation", "#5FB37A"),
       5: ("5 High vegetation", PINE), 6: ("6 Building", POPLAR), 7: ("7 Low noise", CLAY), 9: ("9 Water", BLUE),
       18: ("18 High noise", BERRY)}
fig, ax = plt.subplots(figsize=(12, 5))
ax.fill_between(gx, 100, ground, color=LAND, alpha=0.5, lw=0)
ax.fill_between(gx, ground, water_level, where=chan & (ground < water_level), color=WATER, lw=0)
gb = float(np.interp([bx0, bx1], gx, ground).min())
ax.add_patch(Rectangle((bx0, gb), bx1 - bx0, roof - gb, facecolor=FOG, edgecolor=CORNER, lw=1))
ax.plot(xs, dsm_line, color=BERRY, lw=1.6, label="DSM: highest return in each 1 m cell")
ax.plot(xs, dem_line, color=NAVY, lw=2.2, label="DEM: from ground returns, water flattened")
for c, (lab, col) in CLS.items():
    m = cls == c
    ax.scatter(P[m, 0], P[m, 1], s=9 if c not in (7, 18) else 40, color=col, edgecolor="none" if c not in (7, 18) else NAVY,
               marker="o" if c not in (7, 18) else "X", zorder=3, label=None)
h1 = [Line2D([0], [0], marker="o" if c not in (7, 18) else "X", color="w", markerfacecolor=col, markersize=7, label=lab)
      for c, (lab, col) in CLS.items()]
h2, l2 = ax.get_legend_handles_labels()
leg1 = ax.legend(handles=h1, title="Point class", loc="upper left", bbox_to_anchor=(1.01, 1.0), frameon=False, fontsize=9.5, title_fontsize=10)
ax.add_artist(leg1)
ax.legend(h2, l2, loc="upper left", bbox_to_anchor=(1.01, 0.35), frameon=False, fontsize=9.5)
ax.set_xlim(0, L); ax.set_ylim(104, 146)
ax.set_xlabel("Distance along the profile (m)"); ax.set_ylabel("Elevation (m)")
ax.spines[["top", "right"]].set_visible(False)
save(fig, f"{OUT}/lidar-profile.png")

# 2. Slope at two cell sizes (from the old Chapter 14 figure code)
# Synthetic terrain, 5 m cells over 1 km
rng = np.random.default_rng(14)
n, cs = 200, 5.0
y, x = np.mgrid[0:n, 0:n] * cs
dem = 150 + 30 * np.sin(x / 160) * np.cos(y / 210)
dem += 45 * np.exp(-(((x - 520) / 260) ** 2 + ((y - 480) / 140) ** 2))
dem -= 30 * np.exp(-((y - 0.35 * x - 120) / 70) ** 2)  # a stream valley
noise = rng.normal(size=(n, n))
fy, fx = np.meshgrid(np.fft.fftfreq(n), np.fft.fftfreq(n), indexing="ij")
for k, amp in [(40, 10), (12, 5), (3, 2.5)]:
    g = np.exp(-(fx ** 2 + fy ** 2) * (k ** 2) * 20)
    fld = np.real(np.fft.ifft2(np.fft.fft2(noise) * g))
    dem += amp * fld / fld.std()


def slope_deg(z, size):
    p = np.pad(z, 1, mode="edge")
    a, b, cc = p[:-2, :-2], p[:-2, 1:-1], p[:-2, 2:]
    d, f_, g = p[1:-1, :-2], p[1:-1, 2:], p[2:, :-2]
    h, i = p[2:, 1:-1], p[2:, 2:]
    dzdx = ((cc + 2 * f_ + i) - (a + 2 * d + g)) / (8 * size)
    dzdy = ((g + 2 * h + i) - (a + 2 * b + cc)) / (8 * size)
    return np.degrees(np.arctan(np.hypot(dzdx, dzdy)))


def aggregate(z, k):
    m = z.shape[0] // k
    return z[:m * k, :m * k].reshape(m, k, m, k).mean((1, 3))


s5 = slope_deg(dem, 5)[1:-1, 1:-1]
dem30 = aggregate(dem, 6)
s30 = slope_deg(dem30, 30)[1:-1, 1:-1]
print("slope 5 m mean %.1f max %.1f ; 30 m mean %.1f max %.1f" % (s5.mean(), s5.max(), s30.mean(), s30.max()))
fig = plt.figure(figsize=(14, 5))
ax0 = fig.add_axes([0.02, 0.2, 0.27, 0.7]); ax1 = fig.add_axes([0.31, 0.2, 0.27, 0.7])
cax = fig.add_axes([0.08, 0.1, 0.44, 0.035]); ax2 = fig.add_axes([0.68, 0.2, 0.3, 0.7])
SL = LinearSegmentedColormap.from_list("sl", ["white", SAND, POPLAR, CLAY, BERRY])
vmax = np.percentile(s5, 99)
for ax, arr, ttl in [(ax0, slope_deg(dem, 5), "5 m cells"), (ax1, slope_deg(dem30, 30), "30 m cells")]:
    im = ax.imshow(arr, cmap=SL, vmin=0, vmax=vmax, extent=(0, 1000, 0, 1000))
    ax.set_title(ttl); ax.set_xticks([]); ax.set_yticks([])
cb = fig.colorbar(im, cax=cax, orientation="horizontal"); cb.set_label("Slope (degrees)")
bins = np.linspace(0, vmax, 30)
ax2.hist(s5.ravel(), bins=bins, density=True, histtype="step", lw=2.2, color=PINE, label=f"5 m cells, mean {s5.mean():.1f}°")
ax2.hist(s30.ravel(), bins=bins, density=True, histtype="step", lw=2.2, color=POPLAR, label=f"30 m cells, mean {s30.mean():.1f}°")
ax2.set_xlabel("Slope (degrees)"); ax2.set_ylabel("Share of cells")
ax2.set_yticks([]); ax2.legend(frameon=False)
for sp in ["top", "right"]:
    ax2.spines[sp].set_visible(False)
save(fig, f"{OUT}/slope-resolution.png")

# 3. Viewshed from a tower (from the old Chapter 14 figure code)
ls = LightSource(azdeg=315, altdeg=45)
hs = ls.hillshade(dem, vert_exag=1, dx=cs, dy=cs)
obs_r, obs_c = np.unravel_index(np.argmax(dem[70:130, 90:150]), (60, 60))
obs_r += 70; obs_c += 90


def viewshed(z, orow, ocol, offset, target=1.5):
    zo = z[orow, ocol] + offset
    vis = np.zeros_like(z, bool)
    rows, cols = np.mgrid[0:z.shape[0], 0:z.shape[1]]
    for rr in range(z.shape[0]):
        for cc_ in range(z.shape[1]):
            dist = np.hypot(rr - orow, cc_ - ocol)
            if dist < 1:
                vis[rr, cc_] = True; continue
            m = int(dist * 1.5) + 2
            t = np.linspace(0, 1, m)[1:-1]
            pr = orow + t * (rr - orow); pc = ocol + t * (cc_ - ocol)
            zs = z[np.round(pr).astype(int), np.round(pc).astype(int)]
            ang = (zs - zo) / (t * dist)
            tang = (z[rr, cc_] + target - zo) / dist
            vis[rr, cc_] = tang >= ang.max()
    return vis


v40 = viewshed(dem, obs_r, obs_c, 40)
v10 = viewshed(dem, obs_r, obs_c, 10)
print("visible share: 10 m tower %.0f%%, 40 m tower %.0f%%" % (100 * v10.mean(), 100 * v40.mean()))
fig, axs = plt.subplots(1, 2, figsize=(11, 5.3))
for ax, v, ttl in [(axs[0], v10, f"10 m tower: {100*v10.mean():.0f}% of the area sees it"),
                   (axs[1], v40, f"40 m tower: {100*v40.mean():.0f}% of the area sees it")]:
    ax.imshow(hs, cmap="gray", extent=(0, 1000, 0, 1000), vmin=0, vmax=1, origin="upper")
    ov = np.zeros((n, n, 4)); ov[~v] = list(matplotlib.colors.to_rgb(NAVY)) + [0.6]
    ax.imshow(ov, extent=(0, 1000, 0, 1000), origin="upper")
    ax.plot(obs_c * cs + cs / 2, 1000 - (obs_r * cs + cs / 2), marker="^", ms=13, color=CLAY, mec="white", mew=1.5)
    ax.set_title(ttl, fontsize=12); ax.set_xticks([]); ax.set_yticks([])
    ax.plot([780, 980], [30, 30], color="white", lw=3); ax.text(880, 45, "200 m", color="white", ha="center", fontsize=10)
save(fig, f"{OUT}/viewshed.png")


NB = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def fill(z, eps=1e-4):
    """Priority-flood fill from the edges, with a tiny gradient across flats."""
    n, m = z.shape
    f = z.copy(); done = np.zeros(z.shape, bool); h = []
    for i in range(n):
        for j in range(m):
            if i in (0, n - 1) or j in (0, m - 1):
                heapq.heappush(h, (z[i, j], i, j)); done[i, j] = True
    while h:
        e, i, j = heapq.heappop(h)
        for di, dj in NB:
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < m and not done[a, b]:
                done[a, b] = True
                f[a, b] = max(f[a, b], e + eps)
                heapq.heappush(h, (f[a, b], a, b))
    return f


def d8(f, cs=1.0):
    """Steepest-descent neighbor index for each cell (-1 flows off the edge)."""
    n, m = f.shape
    to = -np.ones(f.shape, int)
    for i in range(n):
        for j in range(m):
            best, k = 0.0, -1
            for di, dj in NB:
                a, b = i + di, j + dj
                if 0 <= a < n and 0 <= b < m:
                    s = (f[i, j] - f[a, b]) / (cs * (1.4142 if di and dj else 1))
                    if s > best:
                        best, k = s, a * m + b
            to[i, j] = k
    return to


def accumulate(f, to):
    acc = np.ones(f.size)
    for idx in np.argsort(-f, axis=None):
        t = to.flat[idx]
        if t >= 0:
            acc[t] += acc[idx]
    return acc.reshape(f.shape)



# 4. D8 on a small grid (from the old Chapter 15 figure code)
E = np.array([[78, 72, 69, 71, 58],
              [74, 67, 56, 49, 46],
              [69, 53, 44, 37, 38],
              [64, 58, 55, 22, 31],
              [68, 61, 47, 21, 16]], float)
to = d8(E); acc = accumulate(E, to) - 1  # cells upstream, as Flow Accumulation counts
fig, axs = plt.subplots(1, 2, figsize=(10, 5.2))
for k, ax in enumerate(axs):
    for i in range(5):
        for j in range(5):
            stream = k == 1 and acc[i, j] >= 4
            ax.add_patch(Rectangle((j, 4 - i), 1, 1, facecolor=BLUE if stream else "white",
                                   alpha=0.55 if stream else 1, edgecolor=CORNER, lw=1))
            if k == 0:
                ax.text(j + 0.5, 4 - i + 0.72, f"{E[i, j]:.0f}", ha="center", va="center", fontsize=10, color=BASIN)
                t = to[i, j]
                if t >= 0:
                    a, b = divmod(t, 5)
                    dx, dy = (b - j) * 0.32, -(a - i) * 0.32
                    ax.add_patch(FancyArrowPatch((j + 0.5 - dx / 2, 4 - i + 0.38 - dy / 2),
                                                 (j + 0.5 + dx / 2, 4 - i + 0.38 + dy / 2),
                                                 arrowstyle="-|>", mutation_scale=12, color=NAVY, lw=1.6))
                else:
                    ax.text(j + 0.5, 4 - i + 0.33, "out", ha="center", va="center", fontsize=9, color=CLAY, fontweight="bold")
            else:
                ax.text(j + 0.5, 4 - i + 0.5, f"{acc[i, j]:.0f}", ha="center", va="center", fontsize=13,
                        fontweight="bold" if stream else "normal", color=NAVY)
    ax.set_xlim(-0.05, 5.05); ax.set_ylim(-0.05, 5.05); ax.set_aspect("equal"); ax.axis("off")
axs[0].set_title("Elevation (m) and D8 flow direction")
axs[1].set_title("Flow accumulation (cells upstream)")
save(fig, f"{OUT}/d8.png")
print("outlet accumulation", acc[4, 4], "stream cells", int((acc >= 4).sum()))

# 5. Stream thresholds in a synthetic watershed, 10 m cells over 2 km
rng = np.random.default_rng(15)
n, cs = 200, 10.0
y, x = np.mgrid[0:n, 0:n] * cs
def noise(scale, amp):
    k = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    spec = np.exp(-k * (scale ** 2) * 20) * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    r = np.real(np.fft.ifft2(spec)); return amp * (r - r.mean()) / r.std()
def fractal(beta, amp):
    k = np.sqrt(np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2)
    k[0, 0] = 1
    spec = k ** (-beta / 2) * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    spec[0, 0] = 0
    r = np.real(np.fft.ifft2(spec)); return amp * (r - r.mean()) / r.std()
cx = 1000 + 150 * np.sin(y / 400)
dem = 90 + 0.03 * (2000 - y) + 40 * (np.sqrt((x - cx) ** 2 + 60 ** 2) / 1000) ** 1.2 + fractal(3.2, 6)
filled = fill(dem)
print("cells raised by fill", int((filled - dem > 0.01).sum()), "max depth", round(float((filled - dem).max()), 2))
to = d8(filled, cs); acc = accumulate(filled, to)
# watershed of the bottom-edge cell with the largest accumulation
out = (n - 1) * n + int(np.argmax(acc[n - 1]))
ws = np.zeros(n * n, bool); ws[out] = True
for idx in np.argsort(filled, axis=None):  # low to high: downstream cells are decided first
    t = to.flat[idx]
    if t >= 0 and ws[t]:
        ws[idx] = True
ws = ws.reshape(n, n)
print("watershed km2", round(ws.sum() * cs * cs / 1e6, 2))
ls = LightSource(azdeg=315, altdeg=45)
hs = ls.hillshade(dem, vert_exag=2.5, dx=cs, dy=cs)
ths = [200, 1000, 5000]
fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.9))
lengths = []
for ax, th in zip(axs, ths):
    ax.imshow(hs, cmap="gray", vmin=0, vmax=1, origin="upper", extent=[0, 2, 0, 2])
    ax.imshow(np.where(ws, np.nan, 1.0), cmap="binary", vmin=0, vmax=1.6, alpha=0.55, origin="upper", extent=[0, 2, 0, 2])
    ax.contour(ws.astype(float), levels=[0.5], colors=[NAVY], linewidths=1.2, origin="upper", extent=[0, 2, 0, 2])
    s = (acc >= th) & ws
    ii, jj = np.nonzero(s)
    L = 0.0
    for i, j in zip(ii, jj):
        t = to[i, j]
        if t >= 0:
            a, b = divmod(t, n)
            if s[a, b]:
                L += cs * (1.4142 if (a != i and b != j) else 1)
                ax.plot([j * cs / 1000 + 0.005, b * cs / 1000 + 0.005], [2 - i * cs / 1000 - 0.005, 2 - a * cs / 1000 - 0.005],
                        color=BLUE, lw=0.8 + 2.4 * min(acc[i, j] / 15000, 1), solid_capstyle="round")
    lengths.append(L / 1000)
    area = th * cs * cs / 1e6
    ax.set_title(f"Threshold {th:,} cells ({area:g} km²)")
    ax.text(0.96, 0.05, f"{L/1000:.1f} km of stream", transform=ax.transAxes, ha="right", fontsize=11, color=NAVY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=3))
    ax.set_xticks([]); ax.set_yticks([])
save(fig, f"{OUT}/stream-thresholds.png")
print("stream km", [round(v, 1) for v in lengths], "max acc", int(acc.max()))

