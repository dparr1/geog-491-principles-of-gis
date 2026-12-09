"""Diagrams for Chapter 16, Remote Sensing and Change Detection (images/remote-sensing/).

Run from the repository root:  python3 scripts/figures/remote_sensing.py
Needs matplotlib and numpy. Spectral curves are simplified typical shapes, and
the land cover maps are synthetic; every statistic is computed from them.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Patch

OUT = "images/remote-sensing"
os.makedirs(OUT, exist_ok=True)

# 1. Spectral signatures (simplified typical shapes)
wl = np.linspace(0.4, 2.5, 1000)
def curve(knots):
    k = np.array(knots)
    y = np.interp(wl, k[:, 0], k[:, 1])
    w = np.ones(25) / 25
    return np.convolve(np.pad(y, 12, mode="edge"), w, mode="valid")
sig = {
    "Healthy vegetation": (PINE, curve([(0.40, .03), (0.48, .04), (0.55, .11), (0.62, .05), (0.67, .04), (0.70, .10), (0.75, .42), (0.90, .48), (1.10, .47), (1.30, .42), (1.45, .20), (1.65, .30), (1.80, .26), (1.95, .08), (2.20, .15), (2.50, .06)])),
    "Dry grass": (POPLAR, curve([(0.40, .06), (0.55, .12), (0.67, .16), (0.75, .26), (0.90, .32), (1.30, .38), (1.45, .25), (1.65, .40), (1.80, .37), (1.95, .18), (2.20, .30), (2.50, .20)])),
    "Bare soil": (BERRY, curve([(0.40, .08), (0.55, .14), (0.67, .20), (0.80, .25), (1.00, .29), (1.30, .33), (1.45, .25), (1.65, .36), (1.80, .35), (1.95, .25), (2.20, .34), (2.50, .30)])),
    "Pavement and roofs": (BASIN, curve([(0.40, .09), (0.55, .11), (0.67, .12), (0.90, .14), (1.30, .16), (1.45, .14), (1.65, .18), (1.95, .15), (2.20, .18), (2.50, .17)])),
    "Clear water": (BLUE, curve([(0.40, .07), (0.50, .07), (0.55, .06), (0.67, .03), (0.75, .01), (0.90, .005), (2.50, .0)])),
}
bands = [("Blue", .45, .52), ("Green", .54, .58), ("Red", .65, .68), ("NIR", .78, .89), ("SWIR 1", 1.57, 1.65), ("SWIR 2", 2.11, 2.29)]
fig, ax = plt.subplots(figsize=(10, 5))
for k, (name, lo, hi) in enumerate(bands):
    ax.axvspan(lo, hi, color=FOG, zorder=0)
    ax.text((lo + hi) / 2, 0.575 if k % 2 == 0 else 0.545, name, ha="center", va="bottom", fontsize=9, color=BASIN)
for lo, hi in [(1.35, 1.42), (1.82, 1.94)]:
    ax.axvspan(lo, hi, color=CORNER, alpha=0.6, zorder=0)
ax.text(1.385, 0.50, "Water\nvapor\nabsorbs", ha="center", fontsize=8.5, color=BASIN)
def bandmean(y, lo, hi):
    return y[(wl >= lo) & (wl <= hi)].mean()
for name, (col, y) in sig.items():
    r, nir = bandmean(y, .65, .68), bandmean(y, .78, .89)
    ndvi = (nir - r) / (nir + r)
    ax.plot(wl, y, color=col, lw=2.2, label=f"{name} (NDVI {ndvi:.2f})")
    print(name, "NDVI", round(ndvi, 2))
ax.set_xlim(0.4, 2.5); ax.set_ylim(0, 0.62)
ax.set_xlabel("Wavelength (micrometers)"); ax.set_ylabel("Reflectance")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=9.5, loc="center left", bbox_to_anchor=(1.01, 0.5))
save(fig, f"{OUT}/spectral-signatures.png")

# 2. Land cover change on a synthetic landscape
rng = np.random.default_rng(16)
n = 90
yy, xx = np.mgrid[0:n, 0:n]
def field(scale):
    k = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    r = np.real(np.fft.ifft2(np.exp(-k * scale ** 2 * 20) * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))))
    return (r - r.mean()) / r.std()
C_WATER, DEV, FOREST, GRASS = 0, 1, 2, 3
lake = (xx - 82) ** 2 / 14 ** 2 + (yy - 50 - 8 * np.sin(xx / 6)) ** 2 / 30 ** 2 < 1
road = np.abs(yy - (20 + 0.45 * xx)) < 1.2
town = np.hypot(xx - 18, yy - 22)
g = field(6); d = field(4)
lc1 = np.full((n, n), FOREST)
lc1[g > 0.7] = GRASS
lc1[(town < 11 + 3 * d) | road] = DEV
lc1[lake] = C_WATER
lc2 = lc1.copy()
near_road = np.abs(yy - (20 + 0.45 * xx)) < 7 + 3 * d
growth = ((town < 20 + 4 * d) | (near_road & (xx < 60)) | (np.hypot(xx - 40, yy - 70) < 9 + 3 * d)) & ~lake
lc2[growth] = DEV
lc2[(field(5) > 1.3) & (lc2 == FOREST)] = GRASS  # new clearing
lc2[lake] = C_WATER
cmap = ListedColormap([BLUE, CLAY, PINE, GINKGO])
land = ~lake
p1 = (lc1[land] == DEV).mean() * 100; p2 = (lc2[land] == DEV).mean() * 100
print("developed share of land", round(p1, 1), round(p2, 1))
chg = np.full((n, n), 0)
chg[(lc1 == FOREST) & (lc2 == DEV)] = 1
chg[(lc1 == GRASS) & (lc2 == DEV)] = 2
chg[(lc1 == FOREST) & (lc2 == GRASS)] = 3
chg[lake] = 4
from_f = (chg[land] == 1).sum(); from_g = (chg[land] == 2).sum()
print("new developed from forest", round(from_f / (from_f + from_g) * 100), "%")
fig, axs = plt.subplots(1, 3, figsize=(13.5, 5.2))
axs[0].imshow(lc1, cmap=cmap, vmin=0, vmax=3, interpolation="nearest")
axs[0].set_title(f"Year 1: {p1:.0f}% of land developed")
axs[1].imshow(lc2, cmap=cmap, vmin=0, vmax=3, interpolation="nearest")
axs[1].set_title(f"Year 20: {p2:.0f}% of land developed")
ccmap = ListedColormap([FOG, CLAY, POPLAR, DUSK, WATER])
axs[2].imshow(chg, cmap=ccmap, vmin=0, vmax=4, interpolation="nearest")
axs[2].set_title("Change from year 1 to year 20")
for ax in axs:
    ax.set_xticks([]); ax.set_yticks([])
axs[0].legend(handles=[Patch(color=c, label=l) for c, l in [(BLUE, "Water"), (CLAY, "Developed"), (PINE, "Forest"), (GINKGO, "Grass and crops")]],
              loc="upper center", bbox_to_anchor=(1.1, -0.03), ncol=4, frameon=False, fontsize=10)
axs[2].legend(handles=[Patch(color=c, label=l) for c, l in [(CLAY, "Forest to developed"), (POPLAR, "Grass and crops to developed"), (DUSK, "Forest to grass and crops"), (FOG, "No change")]],
              loc="upper center", bbox_to_anchor=(0.5, -0.03), ncol=2, frameon=False, fontsize=10)
save(fig, f"{OUT}/change.png")
