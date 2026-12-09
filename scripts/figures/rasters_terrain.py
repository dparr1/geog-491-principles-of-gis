"""Diagrams for Chapter 14, Rasters and Terrain (images/rasters-terrain/).

Run from the repository root:  python3 scripts/figures/rasters_terrain.py
Needs matplotlib and numpy. Terrain is synthetic; every statistic is computed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap, LightSource

OUT = "images/rasters-terrain"
os.makedirs(OUT, exist_ok=True)

# 1. Map algebra: which cells feed one output cell
A = np.array([[3, 5, 6, 2, 1],
              [4, 7, 8, 3, 2],
              [2, 6, 9, 5, 4],
              [1, 3, 4, 6, 7],
              [1, 2, 3, 5, 8]])
Z = np.array([[1, 1, 1, 2, 2],
              [1, 1, 2, 2, 2],
              [1, 3, 3, 2, 2],
              [3, 3, 3, 3, 2],
              [3, 3, 3, 3, 3]])
r, c = 2, 2
focal = A[r-1:r+2, c-1:c+2].mean()
zonal = A[Z == Z[r, c]].mean()
glob = A.mean()
panels = [
    ("Local", np.zeros_like(A, bool) | ((np.arange(5)[:, None] == r) & (np.arange(5)[None, :] == c)), f"2 × the cell's value\n= {2*A[r,c]}"),
    ("Focal", (abs(np.arange(5)[:, None] - r) <= 1) & (abs(np.arange(5)[None, :] - c) <= 1), f"Mean of the 3 × 3 window\n= {focal:.1f}"),
    ("Zonal", Z == Z[r, c], f"Mean of the cell's zone\n= {zonal:.1f}"),
    ("Global", np.ones_like(A, bool), f"Mean of every cell\n= {glob:.1f}"),
]
zone_col = {1: SAND, 2: DOGWOOD, 3: WATER}
fig, axs = plt.subplots(1, 4, figsize=(13, 4.2))
for ax, (name, used, note) in zip(axs, panels):
    for i in range(5):
        for j in range(5):
            fc = zone_col[Z[i, j]] if name == "Zonal" else "white"
            if used[i, j] and name != "Zonal":
                fc = DOGWOOD
            ax.add_patch(Rectangle((j, 4 - i), 1, 1, facecolor=fc, edgecolor=CORNER, lw=1))
            bold = used[i, j]
            ax.text(j + 0.5, 4 - i + 0.5, str(A[i, j]), ha="center", va="center",
                    fontsize=12, fontweight="bold" if bold else "normal", color=NAVY if bold else BASIN)
    ax.add_patch(Rectangle((c, 4 - r), 1, 1, fill=False, edgecolor=CLAY, lw=3))
    ax.set_xlim(-0.05, 5.05); ax.set_ylim(-1.6, 5.05); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(name)
    ax.text(2.5, -0.85, note, ha="center", va="center", fontsize=11, color=NAVY)
save(fig, f"{OUT}/map-algebra.png")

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

# 3. Hillshade and viewshed from a tower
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
