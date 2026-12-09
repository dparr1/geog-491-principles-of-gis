"""Diagrams for Chapter 13, Spatial Regression and GWR (images/spatial-regression/).

Run from the repository root:  python3 scripts/figures/spatial_regression.py
Needs matplotlib and numpy. Data are synthetic; every statistic is computed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, TwoSlopeNorm

OUT = "images/spatial-regression"
os.makedirs(OUT, exist_ok=True)
DIV = LinearSegmentedColormap.from_list("d", [BLUE, WATER, "white", SAND, CLAY])
SEQ = LinearSegmentedColormap.from_list("s", [SAND, DOGWOOD, PINE, NAVY])
N = 20
rng = np.random.default_rng(491)
u, v = np.meshgrid(np.arange(N), np.arange(N))
u, v = u.ravel().astype(float), v.ravel().astype(float)


def smooth_field(scale):
    D = np.hypot(u[:, None] - u[None, :], v[:, None] - v[None, :])
    C = np.exp(-D / scale) + 1e-9 * np.eye(N * N)
    return np.linalg.cholesky(C) @ rng.normal(size=N * N)


def rook():
    W = np.zeros((N * N, N * N))
    for i in range(N * N):
        for j in range(N * N):
            if abs(u[i] - u[j]) + abs(v[i] - v[j]) == 1:
                W[i, j] = 1
    return W / W.sum(1, keepdims=True)


def moran(x, W):
    z = x - x.mean()
    return (len(z) / W.sum()) * (z @ W @ z) / (z @ z)


def ols(X, y):
    X1 = np.c_[np.ones(len(y)), X]
    b = np.linalg.lstsq(X1, y, rcond=None)[0]
    return b, y - X1 @ b


W = rook()
x1 = smooth_field(4)
x2 = smooth_field(6)  # the variable left out
y = 2 + 1.0 * x1 + 1.2 * x2 + rng.normal(0, 0.5, N * N)
_, r_miss = ols(x1, y)
_, r_full = ols(np.c_[x1, x2], y)
I_miss, I_full = moran(r_miss, W), moran(r_full, W)
print("Moran residuals: missing %.2f, full %.2f" % (I_miss, I_full))
fig, axs = plt.subplots(1, 2, figsize=(10.5, 5))
lim = np.abs(np.r_[r_miss, r_full]).max()
for ax, r, ttl in [(axs[0], r_miss, f"One variable left out\nMoran's I = {I_miss:.2f}"),
                   (axs[1], r_full, f"Both variables in the model\nMoran's I = {I_full:.2f}")]:
    im = ax.imshow(r.reshape(N, N), origin="lower", cmap=DIV, norm=TwoSlopeNorm(0, -lim, lim))
    ax.set_title(ttl, fontsize=12); ax.set_xticks([]); ax.set_yticks([])
cb = fig.colorbar(im, ax=axs, fraction=0.03, pad=0.02)
cb.set_label("Residual (observed − predicted)")
save(fig, f"{OUT}/residuals.png")

# GWR: coefficient on x1 rises from west to east
b1 = 0.5 + 1.5 * u / (N - 1)
yg = 3 + b1 * x1 + 0.8 * x2 + rng.normal(0, 0.4, N * N)
bg, rg = ols(np.c_[x1, x2], yg)
X1 = np.c_[np.ones(N * N), x1, x2]
D = np.hypot(u[:, None] - u[None, :], v[:, None] - v[None, :])


def gwr(k):
    B = np.zeros((N * N, 3)); S = np.zeros(N * N)
    for i in range(N * N):
        bw = np.sort(D[i])[k]
        w = np.where(D[i] < bw, (1 - (D[i] / bw) ** 2) ** 2, 0)
        XtW = X1.T * w
        A = np.linalg.solve(XtW @ X1, XtW)
        B[i] = A @ yg
        S[i] = (X1[i] @ A)[i]
    res = yg - (X1 * B).sum(1)
    n, tr = N * N, S.sum()
    s2 = (res @ res) / n
    aicc = 2 * n * np.log(np.sqrt(s2)) + n * np.log(2 * np.pi) + n * (n + tr) / (n - 2 - tr)
    return B, aicc, res


best = min(((k,) + gwr(k)[1:2] for k in range(30, 241, 10)), key=lambda t: t[1])
K = best[0]
B, aicc, rgwr = gwr(K)
X1o = np.c_[np.ones(N * N), x1, x2]
s2o = (rg @ rg) / (N * N)
aicc_ols = 2 * (N * N) * np.log(np.sqrt(s2o)) + (N * N) * np.log(2 * np.pi) + (N * N) * ((N * N) + 3) / ((N * N) - 2 - 3)
print("OLS b1 %.2f AICc %.1f; GWR k %d AICc %.1f; GWR b1 %.2f-%.2f; resid I ols %.2f gwr %.2f" %
      (bg[1], aicc_ols, K, aicc, B[:, 1].min(), B[:, 1].max(), moran(rg, W), moran(rgwr, W)))
fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
vmin, vmax = 0.3, 2.2
for ax, arr, ttl in [(axs[0], b1, "True coefficient"),
                     (axs[1], np.full(N * N, bg[1]), f"OLS: one coefficient, {bg[1]:.2f}"),
                     (axs[2], B[:, 1], f"GWR local coefficients\n({K} nearest neighbors)")]:
    im = ax.imshow(arr.reshape(N, N), origin="lower", cmap=SEQ, vmin=vmin, vmax=vmax)
    ax.set_title(ttl, fontsize=12); ax.set_xticks([]); ax.set_yticks([])
cb = fig.colorbar(im, ax=axs, fraction=0.025, pad=0.02)
cb.set_label("Change in y for a one-unit change in x")
save(fig, f"{OUT}/gwr-coefficients.png")
