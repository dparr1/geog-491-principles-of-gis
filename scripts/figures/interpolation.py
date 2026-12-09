"""Diagrams for Chapter 11, Spatial Interpolation and Geostatistics (images/interpolation/).

Run from the repository root:  python3 scripts/figures/interpolation.py
Needs matplotlib and numpy. Data are synthetic; every statistic is computed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/interpolation"
os.makedirs(OUT, exist_ok=True)
TEMP = LinearSegmentedColormap.from_list("t", [BLUE, WATER, SAND, POPLAR, CLAY])
SE = LinearSegmentedColormap.from_list("s", ["white", CORNER, BASIN, NAVY])


def idw(xs, vs, x, p):
    d = np.abs(x[:, None] - xs[None, :])
    out = np.empty(len(x))
    for i in range(len(x)):
        if d[i].min() < 1e-9:
            out[i] = vs[d[i].argmin()]
        else:
            w = 1 / d[i] ** p
            out[i] = (w * vs).sum() / w.sum()
    return out


# 1. IDW along a transect with three powers
true = lambda x: 15 + 3 * np.sin(0.8 * x) + 0.5 * x
xs = np.array([0.3, 1.1, 1.6, 4.2, 5.0, 7.9, 8.6, 9.7])
vs = true(xs)
x = np.linspace(0, 10, 1001)
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.plot(x, true(x), color=CORNER, lw=3, label="True surface")
for p, col in [(1, PINE), (2, BLUE), (8, CLAY)]:
    ax.plot(x, idw(xs, vs, x, p), color=col, lw=1.8, label=f"IDW, power {p}")
ax.scatter(xs, vs, s=60, color=NAVY, zorder=5, label="Stations")
ax.set_xlabel("Distance along the transect")
ax.set_ylabel("Temperature (°C)")
ax.set_xlim(0, 10)
ax.legend(loc="upper left", frameon=False, fontsize=10, ncol=2)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, f"{OUT}/idw-power.png")

# 2. Empirical semivariogram with a fitted spherical model
def sph(h, nug, psill, rng_):
    h = np.asarray(h, float)
    g = np.where(h < rng_, nug + psill * (1.5 * h / rng_ - 0.5 * (h / rng_) ** 3), nug + psill)
    return np.where(h == 0, 0, g)


def cov_sph(h, nug, psill, rng_):
    c = psill - (sph(h, 0, psill, rng_))
    return c + np.where(h == 0, nug, 0)


rng = np.random.default_rng(12)
P = rng.uniform(0, 10, (220, 2))
D = np.hypot(P[:, None, 0] - P[None, :, 0], P[:, None, 1] - P[None, :, 1])
NUG, PS, RNG = 0.15, 1.0, 3.5
C = cov_sph(D, NUG, PS, RNG) + 1e-9 * np.eye(len(P))
z = np.linalg.cholesky(C) @ rng.normal(size=len(P))
iu = np.triu_indices(len(P), 1)
h, g = D[iu], 0.5 * (z[iu[0]] - z[iu[1]]) ** 2
edges = np.arange(0, 7.01, 0.5)
mid = (edges[:-1] + edges[1:]) / 2
gam = np.array([g[(h >= a) & (h < b)].mean() for a, b in zip(edges[:-1], edges[1:])])
cnt = np.array([((h >= a) & (h < b)).sum() for a, b in zip(edges[:-1], edges[1:])])
best = None
for nug in np.arange(0, 0.6, 0.01):
    for ps in np.arange(0.3, 2.0, 0.01):
        for r in np.arange(1.0, 7.0, 0.05):
            e = (cnt * (gam - sph(mid, nug, ps, r)) ** 2).sum()
            if best is None or e < best[0]:
                best = (e, nug, ps, r)
_, fn, fps, fr = best
print("fitted nugget %.2f psill %.2f range %.2f" % (fn, fps, fr))
fig, ax = plt.subplots(figsize=(9, 4.8))
hh = np.linspace(0.001, 7, 400)
ax.plot(hh, sph(hh, fn, fps, fr), color=PINE, lw=2.2, label="Fitted spherical model")
ax.scatter(mid, gam, s=40, color=NAVY, zorder=5, label="Empirical semivariance")
sill = fn + fps
ax.axhline(sill, color=BASIN, lw=1, ls="--")
ax.axvline(fr, color=BASIN, lw=1, ls="--")
ax.annotate("", xy=(0.12, fn), xytext=(0.12, 0), arrowprops=dict(arrowstyle="<->", color=CLAY, lw=1.6))
ax.text(0.25, fn / 2, f"nugget ≈ {fn:.2f}", color=CLAY, va="center", fontsize=10)
ax.text(0.25, sill + 0.03, f"sill ≈ {sill:.2f}", color=BASIN, va="bottom", fontsize=10)
ax.text(fr + 0.08, 0.12, f"range ≈ {fr:.1f}", color=BASIN, fontsize=10)
ax.set_xlim(0, 7)
ax.set_ylim(0, max(gam.max(), sill) * 1.2)
ax.set_xlabel("Distance between pairs of points (lag)")
ax.set_ylabel("Semivariance")
ax.legend(loc="lower right", frameon=False, fontsize=10)
for s in ["top", "right"]:
    ax.spines[s].set_visible(False)
save(fig, f"{OUT}/semivariogram.png")

# 3. Ordinary kriging prediction and standard error from 30 stations
idx = np.r_[np.where((P[:, 0] < 4) & (P[:, 1] > 5))[0][:14], np.where(~((P[:, 0] < 4) & (P[:, 1] > 5)))[0][:16]]
S, zs = P[idx], z[idx] * 2 + 18  # scale to temperatures
sc_n, sc_ps = fn * 4, fps * 4
n = len(S)
Ds = np.hypot(S[:, None, 0] - S[None, :, 0], S[:, None, 1] - S[None, :, 1])
A = np.ones((n + 1, n + 1)); A[n, n] = 0
A[:n, :n] = sph(Ds, sc_n, sc_ps, fr)
g1 = np.linspace(0, 10, 120)
GX, GY = np.meshgrid(g1, g1)
G = np.c_[GX.ravel(), GY.ravel()]
Dg = np.hypot(G[:, None, 0] - S[None, :, 0], G[:, None, 1] - S[None, :, 1])
b = np.ones((len(G), n + 1)); b[:, :n] = sph(Dg, sc_n, sc_ps, fr)
W = np.linalg.solve(A, b.T)
pred = (W[:n].T @ zs).reshape(GX.shape)
var = (W * b.T).sum(0)
se = np.sqrt(np.clip(var, 0, None)).reshape(GX.shape)
print("pred %.1f-%.1f  se %.2f-%.2f" % (pred.min(), pred.max(), se.min(), se.max()))
fig, axs = plt.subplots(1, 2, figsize=(11, 5))
for ax, arr, cm, title, lab in [(axs[0], pred, TEMP, "Prediction", "°C"), (axs[1], se, SE, "Standard error", "°C")]:
    im = ax.imshow(arr, origin="lower", extent=(0, 10, 0, 10), cmap=cm)
    ax.scatter(S[:, 0], S[:, 1], s=22, facecolor="white", edgecolor=NAVY, lw=1.2, zorder=5)
    ax.set_title(title); ax.set_xticks([]); ax.set_yticks([])
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03); cb.set_label(lab)
save(fig, f"{OUT}/kriging.png")


# 4. Three deterministic methods from the same 25 stations: IDW, spline, natural neighbor
rng4 = np.random.default_rng(411)
truth = lambda x, y: 18 + 2.2 * np.sin(0.55 * x) * np.cos(0.4 * y) + 0.25 * x - 0.15 * y
S4 = rng4.uniform(0.8, 9.2, (25, 2))
z4 = truth(S4[:, 0], S4[:, 1])
g4 = np.linspace(0, 10, 160)
X4, Y4 = np.meshgrid(g4, g4)
G4 = np.c_[X4.ravel(), Y4.ravel()]
D4 = np.hypot(G4[:, None, 0] - S4[None, :, 0], G4[:, None, 1] - S4[None, :, 1])
# IDW, power 2, all stations
w4 = 1 / np.maximum(D4, 1e-9) ** 2
idw4 = ((w4 * z4).sum(1) / w4.sum(1)).reshape(X4.shape)
# Thin-plate spline through the stations (exact), with a linear trend term
def tps_k(r):
    return np.where(r > 0, r ** 2 * np.log(np.maximum(r, 1e-12)), 0.0)
n4 = len(S4)
Ds4 = np.hypot(S4[:, None, 0] - S4[None, :, 0], S4[:, None, 1] - S4[None, :, 1])
Pm = np.c_[np.ones(n4), S4]
M = np.zeros((n4 + 3, n4 + 3)); M[:n4, :n4] = tps_k(Ds4); M[:n4, n4:] = Pm; M[n4:, :n4] = Pm.T
coef = np.linalg.solve(M, np.r_[z4, np.zeros(3)])
spl4 = (tps_k(D4) @ coef[:n4] + np.c_[np.ones(len(G4)), G4] @ coef[n4:]).reshape(X4.shape)
# Natural neighbor (Sibson) by the discrete method: each cell spreads its nearest
# station's value to every cell within its distance to that station
near = D4.argmin(1); rad = D4.min(1)
acc = np.zeros(len(G4)); cnt4 = np.zeros(len(G4))
for k in range(len(G4)):
    m = np.hypot(G4[:, 0] - G4[k, 0], G4[:, 1] - G4[k, 1]) <= rad[k]
    acc[m] += z4[near[k]]; cnt4[m] += 1
nn4 = (acc / np.maximum(cnt4, 1)).reshape(X4.shape)
from shapely.geometry import MultiPoint, Point
hull = MultiPoint([tuple(p) for p in S4]).convex_hull
inside = np.array([hull.covers(Point(x, y)) for x, y in G4]).reshape(X4.shape)
nn4 = np.where(inside, nn4, np.nan)
lo, hi = z4.min(), z4.max()
for name, arr in [("IDW", idw4), ("spline", spl4), ("natural neighbor", nn4)]:
    print("%s: %.2f to %.2f (stations %.2f to %.2f)" % (name, np.nanmin(arr), np.nanmax(arr), lo, hi))
vmin = min(np.nanmin(spl4), lo); vmax = max(np.nanmax(spl4), hi)
fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
for ax, arr, title in [(axs[0], idw4, "IDW, power 2"), (axs[1], spl4, "Spline"), (axs[2], nn4, "Natural neighbor")]:
    im = ax.imshow(arr, origin="lower", extent=(0, 10, 0, 10), cmap=TEMP, vmin=vmin, vmax=vmax)
    ax.contour(X4, Y4, arr, levels=np.arange(14, 24, 0.5), colors=NAVY, linewidths=0.4, alpha=0.6)
    ax.scatter(S4[:, 0], S4[:, 1], s=22, facecolor="white", edgecolor=NAVY, lw=1.2, zorder=5)
    ax.set_title(title); ax.set_xticks([]); ax.set_yticks([])
cb = fig.colorbar(im, ax=axs, fraction=0.02, pad=0.02); cb.set_label("°C")
save(fig, f"{OUT}/deterministic.png")
