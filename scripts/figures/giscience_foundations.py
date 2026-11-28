"""Diagrams for Chapter 1, Foundations of Geographic Information Science
(images/giscience-foundations/).

Run from the repository root:  python3 scripts/figures/giscience_foundations.py
Needs matplotlib, numpy and scipy. Every figure is made from synthetic data
with a fixed random seed, so rerunning gives the same images.
"""
import os, sys
import numpy as np
from scipy.ndimage import gaussian_filter
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MPoly, Rectangle
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/giscience-foundations"
os.makedirs(OUT, exist_ok=True)
TERRAIN = LinearSegmentedColormap.from_list("t", ["#E8F1DC", "#B9D3A0", "#8FB27A", "#C9B48A", "#9C7E5A", "#F2EEE6"])


def surface(n=200, seed=4, smooth=14):
    rng = np.random.default_rng(seed)
    z = gaussian_filter(rng.normal(size=(n, n)), smooth)
    yy, xx = np.mgrid[0:n, 0:n] / n
    z = (z - z.min()) / (z.max() - z.min())
    z = 0.65 * z + 0.35 * (1 - yy)          # higher to the north
    return 120 + 380 * (z - z.min()) / (z.max() - z.min())


def fields_objects():
    z = surface()
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.9))
    ax = axes[0]
    im = ax.imshow(z, cmap=TERRAIN, origin="lower", extent=(0, 10, 0, 10))
    cs = ax.contour(np.linspace(0, 10, z.shape[1]), np.linspace(0, 10, z.shape[0]), z,
                    levels=np.arange(150, 500, 50), colors=BASIN, linewidths=0.5)
    ax.clabel(cs, fontsize=7, fmt="%d m")
    ax.set_title("Field: elevation has a value everywhere")
    cb = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.03)
    cb.set_label("Elevation (m)")
    ax = axes[1]
    ax.set_facecolor("#FAFAF7")
    ax.add_patch(MPoly([(1, 6.2), (2.6, 7.6), (4.2, 7.0), (4.0, 5.4), (2.2, 4.9)], fc=WATER, ec=BLUE, lw=1.5))
    ax.text(2.7, 6.3, "Lake", ha="center", va="center", fontsize=9, color=NAVY)
    ax.plot([0, 3, 5.5, 10], [1.2, 2.5, 2.2, 4.0], color=CLAY, lw=3, solid_capstyle="round")
    ax.plot([5.5, 6.2, 7.0, 7.4], [2.2, 5, 7.5, 10], color=CLAY, lw=2, solid_capstyle="round")
    ax.text(8.6, 3.2, "Roads", fontsize=9, color=CLAY, rotation=18)
    rng = np.random.default_rng(2)
    for x, y in [(6.6, 3.1), (7.5, 3.6), (8.2, 4.6), (6.4, 4.2), (7.6, 5.2), (4.3, 1.5), (3.0, 1.1), (5.2, 3.2)]:
        w, h = rng.uniform(0.35, 0.6, 2)
        ax.add_patch(Rectangle((x, y), w, h, fc=BASIN, ec=NAVY, lw=0.6))
    ax.text(7.9, 6.1, "Buildings", fontsize=9, color=NAVY)
    for x, y in [(1.2, 9.0), (2.0, 8.6), (8.6, 8.8), (9.2, 8.2), (1.5, 3.2)]:
        ax.plot(x, y, "o", ms=7, color="#3F7F3F", mec=NAVY, mew=0.6)
    ax.text(1.0, 9.4, "Trees", fontsize=9, color="#2F5F2F")
    ax.set_xlim(0, 10); ax.set_ylim(0, 10)
    ax.set_title("Objects: discrete things with edges")
    for a in axes:
        a.set_xticks([]); a.set_yticks([]); a.set_aspect("equal")
    save(fig, f"{OUT}/fields-objects.png")


def autocorrelation():
    n = 12
    rng = np.random.default_rng(7)
    g = gaussian_filter(rng.normal(size=(n, n)), 1.6)
    clustered = g > np.median(g)
    random_ = rng.random((n, n)) > 0.5
    dispersed = (np.add.outer(np.arange(n), np.arange(n)) % 2) == 0
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.7))
    titles = ["Positive autocorrelation\n(clustered)", "No autocorrelation\n(random)",
              "Negative autocorrelation\n(dispersed)"]
    from matplotlib.colors import ListedColormap
    cm = ListedColormap([FOG, NAVY])
    for ax, grid, t in zip(axes, [clustered, random_, dispersed], titles):
        ax.imshow(grid, cmap=cm, origin="lower")
        ax.set_xticks(np.arange(-.5, n, 1), minor=True); ax.set_yticks(np.arange(-.5, n, 1), minor=True)
        ax.grid(which="minor", color="white", lw=0.8)
        ax.tick_params(which="both", length=0)
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(t, fontsize=11)
    save(fig, f"{OUT}/autocorrelation.png")


def distance_decay():
    z = surface(n=300, seed=11, smooth=18)
    rng = np.random.default_rng(3)
    pts = rng.integers(0, 300, size=(400, 2))
    vals = z[pts[:, 1], pts[:, 0]] + rng.normal(0, 8, len(pts))
    i, j = np.triu_indices(len(pts), 1)
    d = np.hypot(*(pts[i] - pts[j]).T) / 30   # km on a 10 km square
    diff = np.abs(vals[i] - vals[j])
    sel = rng.choice(np.flatnonzero(d < 10), 2500, replace=False)
    bins = np.linspace(0, 10, 21)
    mids = (bins[:-1] + bins[1:]) / 2
    med = [np.median(diff[(d >= a) & (d < b)]) if ((d >= a) & (d < b)).any() else np.nan for a, b in zip(bins[:-1], bins[1:])]
    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.scatter(d[sel], diff[sel], s=5, color=BLUE, alpha=0.35, lw=0, label="Pairs of sample points")
    ax.plot(mids, med, color=NAVY, lw=2.5, label="Typical (median) difference")
    ax.set_xlabel("Distance between two points (km)")
    ax.set_ylabel("Difference in elevation (m)")
    ax.set_xlim(0, 10); ax.set_ylim(0, None)
    ax.spines[["top", "right"]].set_visible(False)
    ax.legend(frameon=False, loc="upper left")
    save(fig, f"{OUT}/distance-decay.png")


def resolution():
    z = surface()
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.8))
    for ax, cell in zip(axes, [4, 20, 50]):
        n = z.shape[0] // cell
        coarse = z[:n * cell, :n * cell].reshape(n, cell, n, cell).mean(axis=(1, 3))
        ax.imshow(coarse, cmap=TERRAIN, origin="lower", extent=(0, 10, 0, 10), vmin=z.min(), vmax=z.max())
        ax.set_xticks([]); ax.set_yticks([])
        ax.set_title(f"{cell * 50} m cells ({n} × {n})", fontsize=11)
    save(fig, f"{OUT}/resolution.png")


def koch(p0, p1, depth, rng):
    if depth == 0:
        return [p0]
    p0, p1 = np.asarray(p0, float), np.asarray(p1, float)
    v = p1 - p0
    a, b = p0 + v / 3, p0 + 2 * v / 3
    sign = rng.choice([-1, 1])
    peak = a + np.array([[0.5, -sign * np.sqrt(3) / 2], [sign * np.sqrt(3) / 2, 0.5]]) @ (v / 3)
    out = []
    for s, e in [(p0, a), (a, peak), (peak, b), (b, p1)]:
        out += koch(s, e, depth - 1, rng)
    return out


def walk(line, step):
    """Divider (ruler) walk along a polyline: return the points touched."""
    pts = [line[0]]
    cur = line[0]
    k = 1
    while k < len(line):
        if np.hypot(*(line[k] - cur)) >= step:
            # point on segment (k-1, k) at distance step from cur
            a, b = line[k - 1], line[k]
            lo, hi = 0.0, 1.0
            for _ in range(40):
                m = (lo + hi) / 2
                if np.hypot(*(a + m * (b - a) - cur)) < step: lo = m
                else: hi = m
            cur = a + lo * (b - a)
            pts.append(cur)
        else:
            k += 1
    pts.append(line[-1])
    return np.array(pts)


def coastline():
    rng = np.random.default_rng(5)
    line = np.array(koch((0, 0), (10, 0), 5, rng) + [(10, 0)])
    fig, axes = plt.subplots(1, 3, figsize=(10, 3.4))
    for ax, step in zip(axes, [3.0, 1.2, 0.4]):
        ax.fill_between(line[:, 0], line[:, 1], -4, color=LAND, lw=0)
        ax.plot(line[:, 0], line[:, 1], color="#7A9A6A", lw=0.8)
        w = walk(line, step)
        ax.plot(w[:, 0], w[:, 1], "-o", color=CLAY, ms=3, lw=1.6)
        length = np.sum(np.hypot(*np.diff(w, axis=0).T))
        ax.set_title(f"Ruler {step:g} km: length ≈ {length:.0f} km", fontsize=11)
        ax.set_xlim(-0.3, 10.3); ax.set_ylim(-3.2, 3.2); ax.set_aspect("equal")
        ax.set_facecolor(WATER)
        ax.set_xticks([]); ax.set_yticks([])
    save(fig, f"{OUT}/coastline.png")


if __name__ == "__main__":
    fields_objects()
    autocorrelation()
    distance_decay()
    resolution()
    coastline()
