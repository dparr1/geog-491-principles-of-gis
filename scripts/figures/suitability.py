"""Diagrams for Chapter 18, Suitability and Multi-Criteria Decisions (images/suitability/).

Run from the repository root:  python3 scripts/figures/suitability.py
Needs matplotlib and numpy. The landscape is synthetic; scores, AHP weights,
and the sensitivity counts are computed here.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch

OUT = "images/suitability"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(18)
n = 60

def smooth_field(beta=3.0):
    kx = np.fft.fftfreq(n)[:, None]; ky = np.fft.fftfreq(n)[None, :]
    k = np.hypot(kx, ky); k[0, 0] = 1
    f = np.fft.ifft2(np.fft.fft2(rng.normal(size=(n, n))) / k ** (beta / 2)).real
    return (f - f.min()) / (f.max() - f.min())

# Slope (percent), distance to a transmission line (km), land cover classes
slope = 14 * smooth_field(3.2) ** 1.4
yy, xx = np.mgrid[0:n, 0:n]
line_y = 18 + 0.35 * xx + 3 * np.sin(xx / 7)           # a transmission line crossing the area
dist = np.abs(yy - line_y) * 0.15                       # 150 m cells -> km
lc_field = smooth_field(2.6)
lc = np.where(lc_field < 0.42, 2, np.where(lc_field < 0.62, 1, 0))  # 2 pasture/crops, 1 shrub/grass, 0 forest
water = smooth_field(3.5) > 0.9
flood = np.abs(yy - (45 - 0.2 * xx)) < 1.5
exclude = water | flood | (slope > 10)

# Standardize to 1..10
s_slope = np.clip(10 - 9 * slope / 10, 1, 10)
s_dist = np.clip(10 - 9 * dist / 5, 1, 10)
s_lc = np.choose(lc, [3, 7, 10]).astype(float)
w = np.array([0.648, 0.230, 0.122])                    # distance, slope, land cover (AHP)
suit = w[0] * s_dist + w[1] * s_slope + w[2] * s_lc

seq = LinearSegmentedColormap.from_list("suit", [SAND, GINKGO, DOGWOOD, PINE])
fig, axes = plt.subplots(1, 5, figsize=(13.5, 3.6))
panels = [(s_dist, "Distance to line\n(weight 0.65)"), (s_slope, "Slope\n(weight 0.23)"), (s_lc, "Land cover\n(weight 0.12)")]
for ax, (arr, title) in zip(axes[:3], panels):
    ax.imshow(arr, cmap=seq, vmin=1, vmax=10, interpolation="nearest")
    ax.set_title(title, fontsize=10.5, color=NAVY)
axes[0].plot(xx[0], line_y[0], color=NAVY, lw=1.2)
ex = np.where(exclude, 1, 0)
axes[3].imshow(ex, cmap=ListedColormap([FOG, CLAY]), vmin=0, vmax=1, interpolation="nearest")
axes[3].set_title("Exclusions\n(water, floodplain, steep)", fontsize=10.5, color=NAVY)
masked = np.ma.masked_where(exclude, suit)
cm2 = seq.copy(); cm2.set_bad(BASIN)
im = axes[4].imshow(masked, cmap=cm2, vmin=1, vmax=10, interpolation="nearest")
axes[4].set_title("Weighted suitability", fontsize=10.5, color=NAVY)
for ax in axes:
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
for ax, sym, fs in zip(axes[:4], ["+", "+", "then", "="], [18, 18, 10, 18]):
    ax.text(1.11, 0.5, sym, transform=ax.transAxes, ha="center", va="center", fontsize=fs, color=BASIN)
cax = fig.add_axes([0.25, 0.08, 0.5, 0.035])
cb = fig.colorbar(im, cax=cax, orientation="horizontal")
cb.set_label("Score, from 1 (least suitable) to 10 (most suitable)", fontsize=9.5)
fig.legend(handles=[Patch(color=CLAY, label="Excluded"), Patch(color=BASIN, label="Excluded in the result")],
           loc="lower right", bbox_to_anchor=(0.99, 0.0), frameon=False, fontsize=9)
fig.subplots_adjust(left=0.01, right=0.99, top=0.86, bottom=0.2, wspace=0.22)
save(fig, f"{OUT}/weighted-overlay.png")

# Sensitivity: one weight at a time, plus and minus 20%, others rescaled
crit = [s_dist, s_slope, s_lc]
ok = ~exclude
def top10(weights):
    s = sum(wi * c for wi, c in zip(weights, crit))
    cut = np.quantile(s[ok], 0.9)
    return (s >= cut) & ok
scen = [w]
for k in range(3):
    for f in (1.2, 0.8):
        wk = w[k] * f
        wn = w * (1 - wk) / (1 - w[k]); wn[k] = wk
        scen.append(wn)
tops = np.array([top10(s) for s in scen])
count = tops.sum(0)
base = tops[0]
print("scenarios", [np.round(s, 3).tolist() for s in scen])
for i, s in enumerate(scen[1:], 1):
    print(i, "overlap with base", round((tops[i] & base).sum() / base.sum() * 100, 1), "%")
print("top cells in all 7:", int((count == 7).sum()), "of base", int(base.sum()), "; in any:", int((count > 0).sum()))
cls = np.zeros((n, n), int)
cls[(count >= 1) & (count <= 3)] = 1
cls[(count >= 4) & (count <= 6)] = 2
cls[count == 7] = 3
cls[exclude] = 4
cmap = ListedColormap([FOG, GINKGO, DOGWOOD, PINE, BASIN])
fig, ax = plt.subplots(figsize=(6.4, 6.0))
ax.imshow(cls, cmap=cmap, vmin=-0.5, vmax=4.5, interpolation="nearest")
ax.plot(xx[0], line_y[0], color=NAVY, lw=1.5)
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_visible(False)
handles = [Patch(color=PINE, label="In the top 10% in all 7 weight sets"),
           Patch(color=DOGWOOD, label="In 4 to 6 weight sets"),
           Patch(color=GINKGO, label="In 1 to 3 weight sets"),
           Patch(facecolor=FOG, edgecolor=CORNER, label="Never in the top 10%"),
           Patch(color=BASIN, label="Excluded"),
           plt.Line2D([], [], color=NAVY, lw=1.5, label="Transmission line")]
ax.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, frameon=False, fontsize=9.5)
fig.subplots_adjust(left=0.02, right=0.98, top=0.98, bottom=0.18)
save(fig, f"{OUT}/sensitivity.png")
