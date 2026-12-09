"""Diagrams for Chapter 9, Spatial Weights and Global Autocorrelation
(images/spatial-autocorrelation/).

Run from the repository root:  python3 scripts/figures/spatial_autocorrelation.py
Needs matplotlib and numpy. Values are synthetic; Moran's I is computed, not typed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, Circle
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/spatial-autocorrelation"
os.makedirs(OUT, exist_ok=True)
N = 10
CMAP = LinearSegmentedColormap.from_list("unc", [SAND, POPLAR, CLAY, BERRY])


def grid_w(n, queen=False):
    idx = lambda r, c: r * n + c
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
                        W[idx(r, c), idx(rr, cc)] = 1
    return W / W.sum(1, keepdims=True)


def morans_i(x, W):
    z = x - x.mean()
    return len(x) / W.sum() * (z @ W @ z) / (z @ z)


def patterns():
    rng = np.random.default_rng(491)
    W = grid_w(N, queen=False)
    # clustered: smooth surface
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
    out = {}
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.8))
    for ax, (name, x) in zip(axes, [("Clustered", clustered), ("Random", random_), ("Dispersed", dispersed)]):
        I = morans_i(x, W)
        out[name] = I
        ax.imshow(x.reshape(N, N), cmap=CMAP, interpolation="nearest")
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{name}\nMoran's I = {I:.2f}")
    fig.text(0.5, 0.02, "The same 100 values in each panel, arranged three ways. Rook contiguity, row-standardized weights. "
             f"Expected I with no pattern = -1/99 = {-1/99:.2f}.", ha="center", fontsize=10)
    save(fig, f"{OUT}/patterns.png")
    return out, clustered, W


def weights():
    fig, axes = plt.subplots(1, 4, figsize=(15, 4.3))
    # rook and queen on a 5x5 grid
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
    # fixed distance band
    ax = axes[2]
    band = 2.4
    ax.add_patch(Circle(focal, band, fc=BLUE, alpha=0.12, ec=BLUE, lw=1.5, ls="--"))
    ax.scatter(*pts[d > band].T, s=30, c=CORNER, ec=BASIN, zorder=3)
    ax.scatter(*pts[d <= band].T, s=45, c=POPLAR, ec=NAVY, zorder=3)
    ax.scatter(*focal, s=110, c=NAVY, marker="s", zorder=4)
    ax.set_title(f"Fixed distance band\n({(d <= band).sum()} neighbors within the band)")
    # k nearest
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


def scatter(x, W, I):
    z = (x - x.mean()) / x.std()
    lag = W @ z
    fig, ax = plt.subplots(figsize=(6.8, 6.2))
    ax.axhline(0, color=BASIN, lw=0.8); ax.axvline(0, color=BASIN, lw=0.8)
    q = np.where((z >= 0) & (lag >= 0), CLAY, np.where((z < 0) & (lag < 0), BLUE,
                 CORNER))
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


if __name__ == "__main__":
    out, clustered, W = patterns()
    weights()
    s = scatter(clustered, W, out["Clustered"])
    print({k: round(v, 3) for k, v in out.items()}, "slope", round(s, 3))
