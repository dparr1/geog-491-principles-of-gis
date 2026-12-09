"""Diagrams for Chapter 12, Spatial Statistics and Pattern Analysis
(images/spatial-statistics/).

Run from the repository root:  python3 scripts/figures/spatial_statistics.py
Needs matplotlib and numpy. All data are synthetic, and every statistic is
computed, not typed. The figure code comes from the four chapters this one
replaces (spatial weights and Moran's I, local statistics, point patterns, and
spatial regression), plus a new figure on the modifiable areal unit problem.

Figures written:
  weights.png        four ways to define neighbors
  moran-scatter.png  Moran scatterplot of a clustered grid
  kde-bandwidth.png  kernel density of clustered points with two search radii
  lisa-vs-gi.png     Local Moran's I and Gi* on the same values
  maup.png           the scale and zoning effects on simulated households
  gwr-coefficients.png  a coefficient that varies, estimated by OLS and GWR
It also prints the numbers quoted in the chapter text and tables.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle, Patch
from matplotlib.colors import LinearSegmentedColormap, ListedColormap
from math import erf, sqrt

OUT = "images/spatial-statistics"
os.makedirs(OUT, exist_ok=True)
VALCMAP = LinearSegmentedColormap.from_list("unc", [SAND, POPLAR, CLAY, BERRY])
DENS = LinearSegmentedColormap.from_list("d", ["white", SAND, POPLAR, CLAY, BERRY])
SEQ = LinearSegmentedColormap.from_list("s", [SAND, DOGWOOD, PINE, NAVY])


# ---------------------------------------------------------------------------
# Global statistics on a 10 x 10 grid (Moran's I, Geary's C, Moran scatterplot)
# ---------------------------------------------------------------------------
def grid_w(n, queen=False):
    W = np.zeros((n * n, n * n))
    for r in range(n):
        for c in range(n):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) == (0, 0):
                        continue
                    if not queen and dr != 0 and dc != 0:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < n and 0 <= cc < n:
                        W[r * n + c, rr * n + cc] = 1
    return W / W.sum(1, keepdims=True)


def morans_i(x, W):
    z = x - x.mean()
    return len(x) / W.sum() * (z @ W @ z) / (z @ z)


def gearys_c(x, W):
    n = len(x)
    z = x - x.mean()
    diff2 = (x[:, None] - x[None, :]) ** 2
    return (n - 1) * (W * diff2).sum() / (2 * W.sum() * (z @ z))


def grid_arrangements():
    """The same 100 values arranged as clustered, random, and dispersed."""
    N = 10
    rng = np.random.default_rng(491)
    W = grid_w(N, queen=False)
    rr, cc = np.mgrid[0:N, 0:N]
    clustered = (np.sin(rr / 3.2) + np.cos(cc / 2.8) + 0.35 * rng.normal(size=(N, N))).ravel()
    random_ = rng.permutation(clustered)
    while abs(morans_i(random_, W)) > 0.03:   # pick a typical random arrangement
        random_ = rng.permutation(clustered)
    checker = ((rr + cc) % 2).ravel().astype(float)
    srt = np.sort(clustered)
    dispersed = np.empty(N * N)
    dispersed[checker == 1] = srt[50:][rng.permutation(50)]
    dispersed[checker == 0] = srt[:50][rng.permutation(50)]
    stats = {name: (morans_i(x, W), gearys_c(x, W))
             for name, x in [("Clustered", clustered), ("Random", random_), ("Dispersed", dispersed)]}
    return stats, clustered, W


def weights():
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.3))
    for ax, queen, title in [(axes[0], False, "Rook contiguity\n(shared edges)"),
                             (axes[1], True, "Queen contiguity\n(shared edges or corners)")]:
        for r in range(5):
            for c in range(5):
                col = "white"
                if (r, c) == (2, 2):
                    col = NAVY
                elif abs(r - 2) + abs(c - 2) == 1 or (queen and max(abs(r - 2), abs(c - 2)) == 1):
                    col = POPLAR
                ax.add_patch(Rectangle((c, 4 - r), 1, 1, fc=col, ec=BASIN, lw=1))
        ax.set_xlim(-0.2, 5.2); ax.set_ylim(-0.2, 5.2); ax.set_aspect("equal"); ax.axis("off")
        ax.set_title(title)
    rng = np.random.default_rng(7)
    pts = rng.uniform(0, 10, size=(40, 2))
    focal = np.array([5.0, 5.0])
    d = np.hypot(*(pts - focal).T)
    ax = axes[2]
    band = 2.4
    ax.add_patch(Circle(focal, band, fc=BLUE, alpha=0.12, ec=BLUE, lw=1.5, ls="--"))
    ax.scatter(*pts[d > band].T, s=30, c=CORNER, ec=BASIN, zorder=3)
    ax.scatter(*pts[d <= band].T, s=45, c=POPLAR, ec=NAVY, zorder=3)
    ax.scatter(*focal, s=110, c=NAVY, marker="s", zorder=4)
    ax.set_title(f"Fixed distance band\n({(d <= band).sum()} neighbors within the band)")
    ax = axes[3]
    k = 6
    near = np.argsort(d)[:k]
    for i in near:
        ax.plot([focal[0], pts[i, 0]], [focal[1], pts[i, 1]], color=NAVY, lw=0.9, zorder=2)
    mask = np.ones(len(pts), bool); mask[near] = False
    ax.scatter(*pts[mask].T, s=30, c=CORNER, ec=BASIN, zorder=3)
    ax.scatter(*pts[near].T, s=45, c=POPLAR, ec=NAVY, zorder=3)
    ax.scatter(*focal, s=110, c=NAVY, marker="s", zorder=4)
    ax.set_title(f"K nearest neighbors\n(k = {k}, whatever the distance)")
    for ax in axes[2:]:
        ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(CORNER)
    save(fig, f"{OUT}/weights.png")


def moran_scatter(x, W):
    z = (x - x.mean()) / x.std()
    lag = W @ z
    fig, ax = plt.subplots(figsize=(6.8, 6.2))
    ax.axhline(0, color=BASIN, lw=0.8); ax.axvline(0, color=BASIN, lw=0.8)
    q = np.where((z >= 0) & (lag >= 0), CLAY, np.where((z < 0) & (lag < 0), BLUE, CORNER))
    ax.scatter(z, lag, s=34, c=q, ec=NAVY, lw=0.5, zorder=3)
    b = np.polyfit(z, lag, 1)
    xs = np.array([z.min(), z.max()])
    ax.plot(xs, np.polyval(b, xs), color=NAVY, lw=2, zorder=4)
    lim = max(abs(z).max(), abs(lag).max()) * 1.1
    ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim)
    for (tx, ty, lab) in [(0.97, 0.97, "High-High"), (0.03, 0.03, "Low-Low"),
                          (0.97, 0.03, "High-Low"), (0.03, 0.97, "Low-High")]:
        ax.text(tx, ty, lab, transform=ax.transAxes, ha="right" if tx > 0.5 else "left",
                va="top" if ty > 0.5 else "bottom", fontsize=11, fontweight="bold", color=NAVY)
    ax.set_xlabel("Value (z-score)")
    ax.set_ylabel("Spatial lag: mean of neighbors' z-scores")
    ax.set_title(f"Moran scatterplot: slope = {b[0]:.2f} = Moran's I")
    save(fig, f"{OUT}/moran-scatter.png")
    return b[0]


# ---------------------------------------------------------------------------
# Point patterns (nearest neighbor ratio, kernel density)
# ---------------------------------------------------------------------------
SIDE = 10.0


def nn_ratio(p, area=SIDE * SIDE):
    d = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1])
    np.fill_diagonal(d, np.inf)
    return d.min(1).mean() / (0.5 / np.sqrt(len(p) / area))


def point_sets():
    rng = np.random.default_rng(11)
    parents = rng.uniform(1.5, SIDE - 1.5, (6, 2))
    clustered = np.clip(parents[rng.integers(0, 6, 100)] + rng.normal(0, 0.45, (100, 2)), 0, SIDE)
    csr = rng.uniform(0, SIDE, (100, 2))
    g = np.linspace(0.5, SIDE - 0.5, 10)
    xx, yy = np.meshgrid(g, g)
    dispersed = np.c_[xx.ravel(), yy.ravel()] + rng.uniform(-0.18, 0.18, (100, 2))
    ratios = {name: nn_ratio(p) for name, p in
              [("Clustered", clustered), ("Random", csr), ("Dispersed", dispersed)]}
    return ratios, clustered


def kde(p, h, grid=120):
    xs = np.linspace(0, SIDE, grid)
    X, Y = np.meshgrid(xs, xs)
    Z = np.zeros_like(X)
    for (px, py) in p:
        u2 = ((X - px) ** 2 + (Y - py) ** 2) / h ** 2
        Z += np.where(u2 < 1, 3 / (np.pi * h ** 2) * (1 - u2) ** 2, 0)   # quartic kernel
    return Z


def bandwidths(p):
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    for ax, h in zip(axes, [0.5, 2.0]):
        ax.imshow(kde(p, h), origin="lower", extent=[0, SIDE, 0, SIDE], cmap=DENS)
        ax.scatter(*p.T, s=6, c=NAVY, alpha=0.7)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"Search radius {h:g} (" + ("small: spiky, local" if h < 1 else "large: smooth, regional") + ")")
        ax.plot([SIDE - 0.3 - h, SIDE - 0.3], [0.35, 0.35], color=NAVY, lw=3)
        ax.text(SIDE - 0.3, 0.55, f"radius = {h:g}", ha="right", fontsize=10, color=NAVY)
    save(fig, f"{OUT}/kde-bandwidth.png")


# ---------------------------------------------------------------------------
# Local statistics (Local Moran's I, Gi*, multiple testing)
# ---------------------------------------------------------------------------
NL = 20


def queen(n, self_=False):
    W = np.zeros((n * n, n * n))
    for r in range(n):
        for c in range(n):
            for dr in (-1, 0, 1):
                for dc in (-1, 0, 1):
                    if (dr, dc) == (0, 0) and not self_:
                        continue
                    rr, cc = r + dr, c + dc
                    if 0 <= rr < n and 0 <= cc < n:
                        W[r * n + c, rr * n + cc] = 1
    return W


def pnorm2(z):
    return np.array([1 - erf(abs(v) / sqrt(2)) for v in np.atleast_1d(z)])


def gi_star(x, Ws):
    n = len(x); xb = x.mean(); S = np.sqrt((x ** 2).mean() - xb ** 2)
    sw = Ws.sum(1); sw2 = (Ws ** 2).sum(1)
    return (Ws @ x - xb * sw) / (S * np.sqrt((n * sw2 - sw ** 2) / (n - 1)))


def local_moran(x, W, perms=999, rng=None):
    Wr = W / W.sum(1, keepdims=True)
    z = (x - x.mean()) / x.std()
    I = z * (Wr @ z)
    p = np.empty(len(x))
    for i in range(len(x)):
        nb = np.nonzero(W[i])[0]
        others = np.delete(z, i)
        sims = np.array([z[i] * rng.choice(others, len(nb), replace=False).mean() for _ in range(perms)])
        p[i] = (1 + np.sum(np.abs(sims) >= abs(I[i]))) / (perms + 1)
    return I, z, Wr @ z, p


def bh(p, q=0.05):
    m = len(p); order = np.argsort(p)
    ok = p[order] <= q * np.arange(1, m + 1) / m
    k = np.nonzero(ok)[0].max() + 1 if ok.any() else 0
    sig = np.zeros(m, bool); sig[order[:k]] = True
    return sig


def lisa_vs_gi():
    rng = np.random.default_rng(10)
    rr, cc = np.mgrid[0:NL, 0:NL]
    x = (2.2 * np.exp(-(((rr - 5) ** 2 + (cc - 14) ** 2) / 14))
         - 2.0 * np.exp(-(((rr - 14) ** 2 + (cc - 5) ** 2) / 14))
         + 0.45 * rng.normal(size=(NL, NL)))
    x[5, 14] = -1.6      # a low value inside the hot area: a spatial outlier
    x[15, 15] = 3.0      # a lone high value among average ones
    x = x.ravel()
    W = queen(NL); Ws = queen(NL, self_=True)
    I, z, lag, p = local_moran(x, W, rng=rng)
    G = gi_star(x, Ws)
    cls = np.zeros(len(x), int)
    sig = p < 0.05
    cls[sig & (z > 0) & (lag > 0)] = 1
    cls[sig & (z < 0) & (lag < 0)] = 2
    cls[sig & (z > 0) & (lag < 0)] = 3
    cls[sig & (z < 0) & (lag > 0)] = 4
    gb = np.zeros(len(x), int)
    for lev, zc in [(1, 1.645), (2, 1.96), (3, 2.576)]:
        gb[G >= zc] = lev; gb[G <= -zc] = -lev
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6))
    axes[0].imshow(x.reshape(NL, NL), cmap=VALCMAP, interpolation="nearest")
    axes[0].set_title("Values")
    ax = axes[1]
    ax.imshow(cls.reshape(NL, NL), cmap=ListedColormap(["white", CLAY, BLUE, "#F4B6B3", "#B9D9F0"]),
              vmin=0, vmax=4, interpolation="nearest")
    ax.set_title("Local Moran's I (Cluster and Outlier)")
    ax.legend(handles=[Patch(fc=CLAY, label="High-High cluster"), Patch(fc=BLUE, label="Low-Low cluster"),
                       Patch(fc="#F4B6B3", label="High-Low outlier"), Patch(fc="#B9D9F0", label="Low-High outlier"),
                       Patch(fc="white", ec=BASIN, label="Not significant")],
              loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9, frameon=False)
    ax = axes[2]
    ax.imshow(gb.reshape(NL, NL),
              cmap=ListedColormap(["#2166AC", "#67A9CF", "#D1E5F0", "white", "#FDDBC7", "#EF8A62", "#B2182B"]),
              vmin=-3.5, vmax=3.5, interpolation="nearest")
    ax.set_title("Getis-Ord Gi* (Hot Spot Analysis)")
    ax.legend(handles=[Patch(fc="#B2182B", label="Hot spot, 99%"), Patch(fc="#EF8A62", label="Hot spot, 95%"),
                       Patch(fc="#FDDBC7", label="Hot spot, 90%"), Patch(fc="#D1E5F0", label="Cold spot, 90%"),
                       Patch(fc="#67A9CF", label="Cold spot, 95%"), Patch(fc="#2166AC", label="Cold spot, 99%")],
              loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9, frameon=False)
    for ax in axes:
        ax.set_xticks([]); ax.set_yticks([])
        for (r, c) in [(5, 14), (15, 15)]:
            ax.add_patch(plt.Rectangle((c - 0.5, r - 0.5), 1, 1, fill=False, ec=NAVY, lw=2))
    save(fig, f"{OUT}/lisa-vs-gi.png")
    return dict(outlier_lisa=int(cls[5 * NL + 14]), outlier_gibin=int(gb[5 * NL + 14]),
                lone_lisa=int(cls[15 * NL + 15]), lone_gibin=int(gb[15 * NL + 15]))


def multiple_testing():
    """No figure: the counts are quoted in the text."""
    rng = np.random.default_rng(3)
    x = rng.normal(size=NL * NL)
    G = gi_star(x, queen(NL, self_=True))
    p = pnorm2(G)
    return int((p < 0.05).sum()), int(bh(p, 0.05).sum())


# ---------------------------------------------------------------------------
# The modifiable areal unit problem: simulated households, four zonings
# ---------------------------------------------------------------------------
def maup():
    rng = np.random.default_rng(11)
    S, N = 24.0, 8000           # a 24 km square, 8,000 made-up households
    centers = [(11, 13, 2.4, 0.45), (5, 19, 1.6, 0.15), (18, 6, 1.8, 0.15)]
    pts = []
    while len(pts) < N:
        r = rng.random(); acc = 0
        for cx, cy, sd, w in centers:
            acc += w
            if r < acc:
                x, y = rng.normal(cx, sd), rng.normal(cy, sd)
                break
        else:
            x, y = rng.uniform(0, S), rng.uniform(0, S)
        if 0 < x < S and 0 < y < S:
            pts.append((x, y))
    p = np.array(pts)
    z = -1.2 + 0 * p[:, 0]
    for cx, cy, sd, h in [(10, 11.5, 1.6, 2.3), (13.5, 15, 1.2, 1.5), (4, 4, 2.8, 1.0)]:
        z = z + h * np.exp(-((p[:, 0] - cx) ** 2 + (p[:, 1] - cy) ** 2) / (2 * sd ** 2))
    z = z + rng.normal(0, 0.35, N)
    lg = lambda v: 1 / (1 + np.exp(-v))
    poor = (rng.random(N) < lg(-1.0 + 1.1 * z)).astype(int)
    nocar = (rng.random(N) < np.clip(lg(-1.9 + 1.2 * z) + 0.03 * poor, 0, 1)).astype(int)
    r2_hh = np.corrcoef(poor, nocar)[0, 1] ** 2

    def zones(size, off=0.0):
        ix = np.floor((p[:, 0] + off) / size).astype(int)
        iy = np.floor((p[:, 1] + off) / size).astype(int)
        _, inv = np.unique(ix * 1000 + iy, return_inverse=True)
        n = np.bincount(inv); a = np.bincount(inv, poor); b = np.bincount(inv, nocar)
        k = n >= 20
        return b[k] / n[k] * 100, a[k] / n[k] * 100

    panels = [("1 km squares", 1, 0), ("3 km squares", 3, 0), ("6 km squares", 6, 0),
              ("6 km squares, shifted 3 km", 6, 3)]
    fig, axes = plt.subplots(1, 4, figsize=(15.5, 4.6), sharex=True, sharey=True)
    out = {}
    for ax, (title, size, off) in zip(axes, panels):
        xn, yp = zones(size, off)
        r2 = np.corrcoef(xn, yp)[0, 1] ** 2
        out[title] = (len(xn), r2)
        ax.scatter(xn, yp, s=22 if size == 1 else 40, c=PINE if off == 0 else POPLAR,
                   ec=NAVY, lw=0.4, alpha=0.85, zorder=3)
        b = np.polyfit(xn, yp, 1)
        xs = np.array([0, 45])
        ax.plot(xs, np.polyval(b, xs), color=NAVY, lw=1.6, zorder=4)
        ax.set_title(f"{title}\n{len(xn)} zones, R² = {r2:.2f}", fontsize=12)
        ax.set_xlim(0, 45); ax.set_ylim(0, 75)
        ax.set_xlabel("Households with no car (%)")
    axes[0].set_ylabel("Households in poverty (%)")
    fig.text(0.5, -0.04, "The same 8,000 simulated households, counted into four sets of zones "
             f"(zones with 20 or more households). Household by household, R² = {r2_hh:.2f}.",
             ha="center", fontsize=10.5)
    save(fig, f"{OUT}/maup.png")
    return r2_hh, out


# ---------------------------------------------------------------------------
# GWR: a coefficient that rises from west to east
# ---------------------------------------------------------------------------
def gwr_figure():
    N = 20
    rng = np.random.default_rng(491)
    u, v = np.meshgrid(np.arange(N), np.arange(N))
    u, v = u.ravel().astype(float), v.ravel().astype(float)
    D = np.hypot(u[:, None] - u[None, :], v[:, None] - v[None, :])

    def smooth_field(scale):
        C = np.exp(-D / scale) + 1e-9 * np.eye(N * N)
        return np.linalg.cholesky(C) @ rng.normal(size=N * N)

    Wr = np.where(np.abs(u[:, None] - u[None, :]) + np.abs(v[:, None] - v[None, :]) == 1, 1.0, 0.0)
    Wr = Wr / Wr.sum(1, keepdims=True)
    x1 = smooth_field(4)
    x2 = smooth_field(6)
    # The residuals example from the old chapter: leave x2 out and the residuals cluster.
    y = 2 + 1.0 * x1 + 1.2 * x2 + rng.normal(0, 0.5, N * N)
    X1 = np.c_[np.ones(N * N), x1]
    r_miss = y - X1 @ np.linalg.lstsq(X1, y, rcond=None)[0]
    X2 = np.c_[np.ones(N * N), x1, x2]
    r_full = y - X2 @ np.linalg.lstsq(X2, y, rcond=None)[0]
    resid_I = (morans_i(r_miss, Wr), morans_i(r_full, Wr))

    b1 = 0.5 + 1.5 * u / (N - 1)
    yg = 3 + b1 * x1 + 0.8 * x2 + rng.normal(0, 0.4, N * N)
    bg = np.linalg.lstsq(X2, yg, rcond=None)[0]
    rg = yg - X2 @ bg

    def gwr(k):
        B = np.zeros((N * N, 3)); Sd = np.zeros(N * N)
        for i in range(N * N):
            bw = np.sort(D[i])[k]
            w = np.where(D[i] < bw, (1 - (D[i] / bw) ** 2) ** 2, 0)
            XtW = X2.T * w
            A = np.linalg.solve(XtW @ X2, XtW)
            B[i] = A @ yg
            Sd[i] = (X2[i] @ A)[i]
        res = yg - (X2 * B).sum(1)
        n, tr = N * N, Sd.sum()
        s2 = (res @ res) / n
        aicc = 2 * n * np.log(np.sqrt(s2)) + n * np.log(2 * np.pi) + n * (n + tr) / (n - 2 - tr)
        return B, aicc, res

    K = min(range(30, 241, 10), key=lambda k: gwr(k)[1])
    B, aicc, rgwr = gwr(K)
    n = N * N
    s2o = (rg @ rg) / n
    aicc_ols = 2 * n * np.log(np.sqrt(s2o)) + n * np.log(2 * np.pi) + n * (n + 3) / (n - 2 - 3)
    fig, axs = plt.subplots(1, 3, figsize=(14, 4.9))
    for ax, arr, ttl in [(axs[0], b1, "True coefficient"),
                         (axs[1], np.full(n, bg[1]), f"OLS: one coefficient, {bg[1]:.2f}"),
                         (axs[2], B[:, 1], f"GWR local coefficients\n({K} nearest neighbors)")]:
        im = ax.imshow(arr.reshape(N, N), origin="lower", cmap=SEQ, vmin=0.3, vmax=2.2)
        ax.set_title(ttl, fontsize=12); ax.set_xticks([]); ax.set_yticks([])
    cb = fig.colorbar(im, ax=axs, fraction=0.025, pad=0.02)
    cb.set_label("Change in y for a one-unit change in x")
    save(fig, f"{OUT}/gwr-coefficients.png")
    return dict(resid_I_missing=round(resid_I[0], 2), resid_I_full=round(resid_I[1], 2),
                ols_b1=round(bg[1], 2), aicc_ols=round(aicc_ols, 1), gwr_k=K, aicc_gwr=round(aicc, 1),
                resid_I_ols=round(morans_i(rg, Wr), 2), resid_I_gwr=round(morans_i(rgwr, Wr), 2))


if __name__ == "__main__":
    stats, clustered, W = grid_arrangements()
    print("Grid (rook, row-standardized): Moran's I and Geary's C",
          {k: (round(a, 2), round(c, 2)) for k, (a, c) in stats.items()}, "expected I", round(-1 / 99, 3))
    weights()
    print("Moran scatterplot slope", round(moran_scatter(clustered, W), 2))
    ratios, cpts = point_sets()
    print("Nearest neighbor ratios", {k: round(v, 2) for k, v in ratios.items()})
    bandwidths(cpts)
    print("Local statistics", lisa_vs_gi())
    print("Gi* on noise: raw significant, FDR significant", multiple_testing())
    r2_hh, m = maup()
    print("MAUP: household R2", round(r2_hh, 3), {k: (n, round(r, 2)) for k, (n, r) in m.items()})
    print("Regression and GWR", gwr_figure())
