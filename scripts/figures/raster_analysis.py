"""Diagrams for Chapter 7, Raster Analysis and Map Algebra (images/raster-analysis/).

Run from the repository root:  python3 scripts/figures/raster_analysis.py
Needs matplotlib and numpy. Every raster here is synthetic. The focal and
zonal values, the resampling counts, the suitability scores, the AHP weights,
and the sensitivity counts are computed here and printed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from matplotlib.patches import Patch

OUT = "images/raster-analysis"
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


# ---------------------------------------------------------------------------
# Focal and zonal operations on a small synthetic raster
# ---------------------------------------------------------------------------
rng2 = np.random.default_rng(7)
m = 6
vals = np.clip(np.round(2 + 0.9 * np.add.outer(np.arange(m), np.arange(m)) / 1.5
                        + rng2.normal(0, 1.2, (m, m))), 1, 9).astype(int)
# Focal mean in a 3 x 3 window; at the edges only the cells that exist are used
foc = np.zeros((m, m))
for i in range(m):
    for j in range(m):
        foc[i, j] = vals[max(i - 1, 0):i + 2, max(j - 1, 0):j + 2].mean()
zones = np.zeros((m, m), int)
zones[:, 3:] = 1
zones[3:, :3] = 2
zones[4:, 3:] = 2
zmean = {z: vals[zones == z].mean() for z in range(3)}
zonal = np.vectorize(zmean.get)(zones)
print("input raster\n", vals)
print("focal mean (row 2, col 2):", round(foc[2, 2], 2), " corner:", round(foc[0, 0], 2))
print("zonal means:", {k: round(v, 2) for k, v in zmean.items()},
      "counts:", {z: int((zones == z).sum()) for z in range(3)},
      " global mean:", round(vals.mean(), 2))

seqv = LinearSegmentedColormap.from_list("vals", [SAND, GINKGO, DOGWOOD, PINE])
zone_cols = [GINKGO, DOGWOOD, BLUE]
fig, axes = plt.subplots(1, 4, figsize=(13.5, 3.9))
def grid(ax, arr, fmt, cmap=seqv, colors=None, vmin=1, vmax=9):
    if colors is None:
        ax.imshow(arr, cmap=cmap, vmin=vmin, vmax=vmax, interpolation="nearest")
    else:
        ax.imshow(zones, cmap=ListedColormap(colors), vmin=-0.5, vmax=2.5, interpolation="nearest")
    for i in range(m):
        for j in range(m):
            ax.text(j, i, fmt(arr[i, j]), ha="center", va="center", fontsize=9.5, color=NAVY)
    ax.set_xticks(np.arange(-0.5, m, 1), minor=True); ax.set_yticks(np.arange(-0.5, m, 1), minor=True)
    ax.grid(which="minor", color="white", lw=1.2)
    ax.tick_params(which="both", length=0); ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
grid(axes[0], vals, lambda v: f"{v:d}")
axes[0].add_patch(plt.Rectangle((0.5, 0.5), 3, 3, fill=False, ec=CLAY, lw=2.2))
axes[0].add_patch(plt.Rectangle((1.5, 1.5), 1, 1, fill=False, ec=NAVY, lw=1.6))
axes[0].set_title("Input raster", fontsize=11, color=NAVY)
grid(axes[1], foc, lambda v: f"{v:.1f}")
axes[1].add_patch(plt.Rectangle((1.5, 1.5), 1, 1, fill=False, ec=CLAY, lw=2.2))
axes[1].set_title("Focal mean, 3 × 3 window", fontsize=11, color=NAVY)
grid(axes[2], zones, lambda v: "ABC"[v], colors=zone_cols)
axes[2].set_title("Zone raster", fontsize=11, color=NAVY)
grid(axes[3], zonal, lambda v: f"{v:.1f}")
axes[3].set_title("Zonal mean", fontsize=11, color=NAVY)
fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.03, wspace=0.12)
save(fig, f"{OUT}/focal-zonal.png")

# ---------------------------------------------------------------------------
# Resampling: categorical land cover and a continuous profile
# ---------------------------------------------------------------------------
rng3 = np.random.default_rng(31)
nf, fac = 24, 4
def smooth2(nn, beta, r):
    kx = np.fft.fftfreq(nn)[:, None]; ky = np.fft.fftfreq(nn)[None, :]
    k = np.hypot(kx, ky); k[0, 0] = 1
    f = np.fft.ifft2(np.fft.fft2(r.normal(size=(nn, nn))) / k ** (beta / 2)).real
    return (f - f.min()) / (f.max() - f.min())
fld = smooth2(nf, 4.0, rng3)
codes = np.where(fld < 0.5, 41, 82)                     # 41 deciduous forest, 82 cultivated crops
fy, fx = np.mgrid[0:nf, 0:nf]
stream = np.abs(fx - (5 + 0.55 * fy + 2.0 * np.sin(fy / 3.5))) < 0.5
codes[stream] = 11                                      # a one-cell-wide stream (open water)
nc = nf // fac
blocks = codes.reshape(nc, fac, nc, fac).swapaxes(1, 2).reshape(nc, nc, fac * fac)
near = codes[fac // 2::fac, fac // 2::fac]              # the input cell nearest each output center
def mode(a):
    u, c = np.unique(a, return_counts=True)
    return u[np.argmax(c)]
maj = np.apply_along_axis(mode, 2, blocks)
c = fac // 2
bil = (codes[c - 1::fac, c - 1::fac] + codes[c::fac, c - 1::fac]
       + codes[c - 1::fac, c::fac] + codes[c::fac, c::fac]) / 4.0   # 4 nearest centers, equal weights
valid = np.isin(bil, [11, 41, 82])
def shares(a):
    return {k: round(float((a == k).mean() * 100), 1) for k in (11, 41, 82)}
print("fine shares %", shares(codes))
print("nearest shares %", shares(near), " majority shares %", shares(maj))
print("bilinear: cells that are not a real class:", int((~valid).sum()), "of", nc * nc,
      " values:", sorted(set(np.round(bil[~valid], 2).tolist())))

lc_cols = {11: BLUE, 41: PINE, 82: GINKGO}
def lc_rgb(a):
    from matplotlib.colors import to_rgb
    out = np.zeros(a.shape + (3,))
    for k, col in lc_cols.items():
        out[a == k] = to_rgb(col)
    return out
from matplotlib.colors import to_rgb
fig = plt.figure(figsize=(13.5, 7.4))
gs = fig.add_gridspec(2, 4, height_ratios=[1, 0.85], hspace=0.38, wspace=0.12)
titles = ["Original, 24 × 24 cells", "Nearest neighbor, 6 × 6", "Majority, 6 × 6", "Bilinear on class codes, 6 × 6"]
for k, (arr, t) in enumerate(zip([codes, near, maj, None], titles)):
    ax = fig.add_subplot(gs[0, k])
    if arr is not None:
        ax.imshow(lc_rgb(arr), interpolation="nearest")
    else:
        rgb = np.zeros((nc, nc, 3))
        for kk, col in lc_cols.items():
            rgb[bil == kk] = to_rgb(col)
        rgb[~valid] = to_rgb(CLAY)
        ax.imshow(rgb, interpolation="nearest")
        for i in range(nc):
            for j in range(nc):
                if not valid[i, j]:
                    ax.text(j, i, f"{bil[i, j]:.0f}", ha="center", va="center", fontsize=8.5, color="white")
    ax.set_title(t, fontsize=10.5, color=NAVY)
    ax.set_xticks([]); ax.set_yticks([])
    for s in ax.spines.values():
        s.set_visible(False)
fig.legend(handles=[Patch(color=BLUE, label="11 Open water"), Patch(color=PINE, label="41 Deciduous forest"),
                    Patch(color=GINKGO, label="82 Cultivated crops"), Patch(color=CLAY, label="Not a real class")],
           loc="upper center", bbox_to_anchor=(0.5, 0.505), ncol=4, frameon=False, fontsize=9.5)

# Continuous: a profile across a river bluff, 30 m input cells resampled to 1 m
xc = np.arange(0, 300, 30) + 15.0                        # input cell centers (m)
zc = np.where(xc < 150, 120.0, 150.0)                    # a 30 m bluff between two flats
xf = np.arange(15, 286, 1.0)
idx = np.clip(np.round((xf - 15) / 30).astype(int), 0, len(xc) - 1)
z_near = zc[idx]
z_bil = np.interp(xf, xc, zc)
def keys(t, a=-0.5):
    t = np.abs(t)
    return np.where(t <= 1, (a + 2) * t**3 - (a + 3) * t**2 + 1,
                    np.where(t < 2, a * t**3 - 5 * a * t**2 + 8 * a * t - 4 * a, 0.0))
zp = np.concatenate([[zc[0]], zc, [zc[-1]]])            # pad by repeating the edge cells
u = (xf - 15) / 30
i0 = np.floor(u).astype(int)
z_cub = np.zeros_like(xf)
for off in (-1, 0, 1, 2):
    z_cub += zp[np.clip(i0 + off + 1, 0, len(zp) - 1)] * keys(u - (i0 + off))
print("profile input range:", zc.min(), zc.max(), " cubic range:", round(z_cub.min(), 2), round(z_cub.max(), 2))
ax = fig.add_subplot(gs[1, :])
ax.plot(xf, z_near, color=BASIN, lw=1.6, label="Nearest neighbor (steps)")
ax.plot(xf, z_bil, color=PINE, lw=2.0, label="Bilinear (straight ramps)")
ax.plot(xf, z_cub, color=BERRY, lw=2.0, ls="--", label="Cubic convolution (smooth, overshoots)")
ax.plot(xc, zc, "o", color=NAVY, ms=6, label="Input cell centers, 30 m apart")
ax.axhline(zc.max(), color=CORNER, lw=0.8); ax.axhline(zc.min(), color=CORNER, lw=0.8)
ax.set_xlabel("Distance along the profile (m)"); ax.set_ylabel("Elevation (m)")
ax.set_title("A profile across a river bluff, resampled from 30 m to 1 m", fontsize=10.5, color=NAVY)
ax.legend(loc="upper left", frameon=False, fontsize=9.5)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
save(fig, f"{OUT}/resampling.png")
