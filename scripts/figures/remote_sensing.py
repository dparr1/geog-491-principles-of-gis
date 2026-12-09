"""Diagrams for Chapter 16, Remote Sensing Integration (images/remote-sensing/).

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

# 3. Simulated storm change detection: NDVI before and after, and the difference
from matplotlib.colors import LinearSegmentedColormap
rng3 = np.random.default_rng(924)
N3 = 200                      # 200 x 200 cells of 10 m: a 2 km square
yy, xx = np.mgrid[0:N3, 0:N3]
river_y = 95 + 18 * np.sin(xx / 32.0)                      # a winding river, west to east
dist_r = np.abs(yy - river_y)
before = 0.80 + rng3.normal(0, 0.035, (N3, N3))            # forest
water0 = dist_r <= 3
before[water0] = -0.25 + rng3.normal(0, 0.03, water0.sum())
bank = (dist_r > 3) & (dist_r <= 9)                        # floodplain fields, roads, houses
before[bank] = 0.55 + rng3.normal(0, 0.06, bank.sum())
# After: autumn decline everywhere, a scoured river corridor, and landslide scars
after = before - 0.06 + rng3.normal(0, 0.04, (N3, N3))
scour = (dist_r > 3) & (dist_r <= 7 + 5 * (np.sin(xx / 11.0) > 0.3))
after[scour] = 0.10 + rng3.normal(0, 0.05, scour.sum())
after[water0] = -0.25 + rng3.normal(0, 0.03, water0.sum())
slides = np.zeros((N3, N3), bool)
for k in range(14):
    x0 = rng3.uniform(10, 190)
    side = 1 if k % 2 else -1
    ystart = river_y[0, int(x0)] + side * rng3.uniform(55, 90)
    length = abs(ystart - river_y[0, int(x0)]) - rng3.uniform(8, 25)
    width = rng3.uniform(1.2, 2.6)
    t = np.linspace(0, 1, 300)
    for tt in t:
        cy = ystart - side * tt * length
        cx = x0 + 6 * np.sin(tt * 3 + k)
        w = width * (0.6 + 0.8 * tt)
        m = (xx - cx) ** 2 + (yy - cy) ** 2 <= w ** 2
        slides |= m
slides &= ~water0
after[slides] = 0.12 + rng3.normal(0, 0.06, slides.sum())
diff = after - before
true_dist = (slides | scour) & ~water0
land = ~water0
ha = 0.01                                                  # one 10 m cell = 0.01 ha
for thr in (-0.3, -0.1):
    det = (diff < thr) & land
    hit = (det & true_dist).sum(); fa = (det & ~true_dist).sum()
    print("threshold %.1f: detected %.1f ha, %.0f%% of %.1f ha disturbed found, %.1f ha false" % (
        thr, det.sum() * ha, 100 * hit / true_dist.sum(), true_dist.sum() * ha, fa * ha))
print("forest mean NDVI before %.2f after %.2f" % (before[~(water0 | bank | slides)].mean(), after[~(water0 | bank | slides)].mean()))
NDV = LinearSegmentedColormap.from_list("ndvi", [BLUE, WATER, SAND, DOGWOOD, PINE, NAVY])
DIF = LinearSegmentedColormap.from_list("dif", [CLAY, "#F6B2AF", "white", DOGWOOD, PINE])
fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
for ax, arr, title, cm, lo, hi in [(axs[0], before, "NDVI before the storm", NDV, -0.4, 1.0),
                                   (axs[1], after, "NDVI after the storm", NDV, -0.4, 1.0),
                                   (axs[2], diff, "Difference (after minus before)", DIF, -0.8, 0.8)]:
    im = ax.imshow(arr, cmap=cm, vmin=lo, vmax=hi, interpolation="nearest")
    ax.set_title(title, fontsize=12); ax.set_xticks([]); ax.set_yticks([])
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
axs[2].contour((diff < -0.3) & land, levels=[0.5], colors=NAVY, linewidths=0.6)
save(fig, f"{OUT}/storm-change.png")
