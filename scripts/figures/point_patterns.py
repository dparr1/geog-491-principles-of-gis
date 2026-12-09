"""Diagrams for Chapter 11, Point Pattern Analysis (images/point-patterns/).

Run from the repository root:  python3 scripts/figures/point_patterns.py
Needs matplotlib and numpy. Points are synthetic; every statistic is computed.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/point-patterns"
os.makedirs(OUT, exist_ok=True)
SIDE = 10.0
DENS = LinearSegmentedColormap.from_list("d", ["white", SAND, POPLAR, CLAY, BERRY])


def nn_ratio(p, area=SIDE * SIDE):
    d = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1])
    np.fill_diagonal(d, np.inf)
    obs = d.min(1).mean()
    exp = 0.5 / np.sqrt(len(p) / area)
    return obs / exp


def csr(rng, n=100):
    return rng.uniform(0, SIDE, (n, 2))


def clustered(rng, n=100):
    parents = rng.uniform(1.5, SIDE - 1.5, (6, 2))
    kids = parents[rng.integers(0, 6, n)] + rng.normal(0, 0.45, (n, 2))
    return np.clip(kids, 0, SIDE)


def dispersed(rng, n=100):
    g = np.linspace(0.5, SIDE - 0.5, 10)
    xx, yy = np.meshgrid(g, g)
    return np.c_[xx.ravel(), yy.ravel()] + rng.uniform(-0.18, 0.18, (n, 2))


def patterns():
    rng = np.random.default_rng(11)
    sets = [("Clustered", clustered(rng)), ("Random (CSR)", csr(rng)), ("Dispersed", dispersed(rng))]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.9))
    out = {}
    for ax, (name, p) in zip(axes, sets):
        R = nn_ratio(p); out[name] = R
        ax.scatter(*p.T, s=16, c=NAVY)
        ax.set_xlim(0, SIDE); ax.set_ylim(0, SIDE); ax.set_aspect("equal")
        ax.set_xticks([]); ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color(BASIN)
        ax.set_title(f"{name}\nNearest neighbor ratio R = {R:.2f}")
    fig.text(0.5, 0.02, "100 points in each square. R < 1 means clustered, R near 1 random, R > 1 dispersed.",
             ha="center", fontsize=10.5)
    save(fig, f"{OUT}/patterns.png")
    return out, sets


def ripley_L(p, ds, area=SIDE * SIDE):
    n = len(p)
    d = np.hypot(p[:, None, 0] - p[None, :, 0], p[:, None, 1] - p[None, :, 1])
    np.fill_diagonal(d, np.inf)
    # simple border correction: count only focal points at least d from the edge
    out = []
    edge = np.minimum.reduce([p[:, 0], p[:, 1], SIDE - p[:, 0], SIDE - p[:, 1]])
    for r in ds:
        foc = edge >= r
        if foc.sum() < 5:
            out.append(np.nan); continue
        lam = n / area
        K = (d[foc] < r).sum() / foc.sum() / lam
        out.append(np.sqrt(K / np.pi))
    return np.array(out)


def ripley(sets):
    rng = np.random.default_rng(5)
    ds = np.linspace(0.1, 2.5, 25)
    p = sets[0][1]
    L = ripley_L(p, ds)
    sims = np.array([ripley_L(csr(rng, len(p)), ds) for _ in range(99)])
    lo, hi = np.nanmin(sims, 0), np.nanmax(sims, 0)
    fig, ax = plt.subplots(figsize=(7.4, 5.4))
    ax.fill_between(ds, lo, hi, color=CORNER, alpha=0.8, label="Envelope from 99 random patterns")
    ax.plot(ds, ds, color=BASIN, lw=1.2, ls="--", label="Expected under CSR: L(d) = d")
    ax.plot(ds, L, color=CLAY, lw=2.5, label="Observed L(d), clustered points")
    ax.set_xlabel("Distance d")
    ax.set_ylabel("L(d)")
    ax.legend(frameon=False, loc="upper left", fontsize=10)
    ax.set_title("Ripley's K, as the L function")
    save(fig, f"{OUT}/ripley.png")


def kde(p, h, grid=120):
    xs = np.linspace(0, SIDE, grid)
    X, Y = np.meshgrid(xs, xs)
    Z = np.zeros_like(X)
    for (px, py) in p:
        u2 = ((X - px) ** 2 + (Y - py) ** 2) / h ** 2
        Z += np.where(u2 < 1, 3 / (np.pi * h ** 2) * (1 - u2) ** 2, 0)   # quartic kernel
    return Z


def bandwidths(sets):
    p = sets[0][1]
    fig, axes = plt.subplots(1, 2, figsize=(11, 5.4))
    for ax, h in zip(axes, [0.5, 2.0]):
        Z = kde(p, h)
        ax.imshow(Z, origin="lower", extent=[0, SIDE, 0, SIDE], cmap=DENS)
        ax.scatter(*p.T, s=6, c=NAVY, alpha=0.7)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"Search radius {h:g} (" + ("small: spiky, local" if h < 1 else "large: smooth, regional") + ")")
        ax.plot([SIDE - 0.3 - h, SIDE - 0.3], [0.35, 0.35], color=NAVY, lw=3)
        ax.text(SIDE - 0.3, 0.55, f"radius = {h:g}", ha="right", fontsize=10, color=NAVY)
    save(fig, f"{OUT}/kde-bandwidth.png")


if __name__ == "__main__":
    out, sets = patterns()
    print({k: round(v, 2) for k, v in out.items()})
    ripley(sets)
    bandwidths(sets)
