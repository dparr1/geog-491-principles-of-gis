"""Diagrams for Chapter 10, Local Statistics and Hot Spots (images/hot-spot-analysis/).

Run from the repository root:  python3 scripts/figures/hot_spot_analysis.py
Needs matplotlib and numpy. Values are synthetic; every statistic is computed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, LinearSegmentedColormap
from matplotlib.patches import Patch
from math import erf, sqrt

OUT = "images/hot-spot-analysis"
os.makedirs(OUT, exist_ok=True)
N = 20
VALCMAP = LinearSegmentedColormap.from_list("unc", [SAND, POPLAR, CLAY, BERRY])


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
    num = Ws @ x - xb * sw
    den = S * np.sqrt((n * sw2 - sw ** 2) / (n - 1))
    return num / den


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
    thresh = q * np.arange(1, m + 1) / m
    ok = p[order] <= thresh
    k = np.nonzero(ok)[0].max() + 1 if ok.any() else 0
    sig = np.zeros(m, bool); sig[order[:k]] = True
    return sig


def surface(rng):
    rr, cc = np.mgrid[0:N, 0:N]
    hot = 2.2 * np.exp(-(((rr - 5) ** 2 + (cc - 14) ** 2) / 14))
    cold = -2.0 * np.exp(-(((rr - 14) ** 2 + (cc - 5) ** 2) / 14))
    x = hot + cold + 0.45 * rng.normal(size=(N, N))
    x[5, 14] = -1.6      # a low value inside the hot area: a spatial outlier
    x[15, 15] = 3.0      # a lone high value among average ones
    return x.ravel()


def lisa_vs_gi():
    rng = np.random.default_rng(10)
    x = surface(rng)
    W = queen(N); Ws = queen(N, self_=True)
    I, z, lag, p = local_moran(x, W, rng=rng)
    G = gi_star(x, Ws)
    pg = pnorm2(G)
    # LISA classes
    cls = np.zeros(len(x), int)          # 0 not significant
    sig = p < 0.05
    cls[sig & (z > 0) & (lag > 0)] = 1   # HH
    cls[sig & (z < 0) & (lag < 0)] = 2   # LL
    cls[sig & (z > 0) & (lag < 0)] = 3   # HL
    cls[sig & (z < 0) & (lag > 0)] = 4   # LH
    # Gi* bins
    gb = np.zeros(len(x), int)
    for lev, zc in [(1, 1.645), (2, 1.96), (3, 2.576)]:
        gb[G >= zc] = lev; gb[G <= -zc] = -lev
    fig, axes = plt.subplots(1, 3, figsize=(15, 5.6))
    ax = axes[0]
    ax.imshow(x.reshape(N, N), cmap=VALCMAP, interpolation="nearest")
    ax.set_title("Values")
    ax = axes[1]
    lcmap = ListedColormap(["white", CLAY, BLUE, "#F4B6B3", "#B9D9F0"])
    ax.imshow(cls.reshape(N, N), cmap=lcmap, vmin=0, vmax=4, interpolation="nearest")
    ax.set_title("Local Moran's I (Cluster and Outlier)")
    ax.legend(handles=[Patch(fc=CLAY, label="High-High cluster"), Patch(fc=BLUE, label="Low-Low cluster"),
                       Patch(fc="#F4B6B3", label="High-Low outlier"), Patch(fc="#B9D9F0", label="Low-High outlier"),
                       Patch(fc="white", ec=BASIN, label="Not significant")],
              loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9, frameon=False)
    ax = axes[2]
    gcmap = ListedColormap(["#2166AC", "#67A9CF", "#D1E5F0", "white", "#FDDBC7", "#EF8A62", "#B2182B"])
    ax.imshow(gb.reshape(N, N), cmap=gcmap, vmin=-3.5, vmax=3.5, interpolation="nearest")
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
    return dict(outlier_lisa=cls[5 * N + 14], outlier_gibin=gb[5 * N + 14],
                lone_lisa=cls[15 * N + 15], lone_gibin=gb[15 * N + 15],
                n_hh=(cls == 1).sum(), n_hot=(gb > 0).sum())


def multiple_testing():
    rng = np.random.default_rng(3)
    x = rng.normal(size=N * N)
    Ws = queen(N, self_=True)
    G = gi_star(x, Ws)
    p = pnorm2(G)
    raw = p < 0.05
    fdr = bh(p, 0.05)
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.3))
    for ax, sig, title in [(axes[0], raw, f"No correction: {raw.sum()} 'hot' or 'cold' cells"),
                           (axes[1], fdr, f"FDR correction: {fdr.sum()} cells")]:
        img = np.where(sig, np.sign(G), 0).reshape(N, N)
        ax.imshow(img, cmap=ListedColormap(["#2166AC", "white", "#B2182B"]), vmin=-1, vmax=1, interpolation="nearest")
        ax.set_title(title, fontsize=12)
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(BASIN)
    fig.text(0.5, 0.02, "Gi* on 400 cells of pure random noise, p < 0.05. Every colored cell is a false positive.",
             ha="center", fontsize=10.5)
    save(fig, f"{OUT}/multiple-testing.png")
    return raw.sum(), fdr.sum()


if __name__ == "__main__":
    print(lisa_vs_gi())
    print(multiple_testing())
