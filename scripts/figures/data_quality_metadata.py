"""Diagrams for Chapter 4, Data Quality, Uncertainty, and Metadata
(images/data-quality-metadata/).

Run from the repository root:  python3 scripts/figures/data_quality_metadata.py
Needs matplotlib and numpy. All data are simulated with a fixed seed, so
rerunning gives the same images.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/data-quality-metadata"
os.makedirs(OUT, exist_ok=True)


def error_vectors():
    rng = np.random.default_rng(491)
    # 20 checkpoints spread over a 4 km square, about 5 per quarter
    pts = []
    for qx in (0, 2000):
        for qy in (0, 2000):
            pts.append(rng.uniform(250, 1750, size=(5, 2)) + [qx, qy])
    pts = np.vstack(pts)
    err = rng.normal(0, 1.6, size=(20, 2))
    panels = [("Random error", err), ("Bias plus random error", err + [1.41, 1.41])]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2))
    for ax, (title, e) in zip(axes, panels):
        ax.axhline(2000, color=CORNER, lw=1, ls="--"); ax.axvline(2000, color=CORNER, lw=1, ls="--")
        ax.quiver(pts[:, 0], pts[:, 1], e[:, 0] * 100, e[:, 1] * 100, angles="xy",
                  scale_units="xy", scale=1, color=CLAY, width=0.006, headwidth=4)
        ax.plot(pts[:, 0], pts[:, 1], "o", color=NAVY, ms=6, mec="white", mew=1)
        mx, my = e.mean(axis=0)
        rx, ry = np.sqrt((e ** 2).mean(axis=0))
        rr = np.hypot(rx, ry)
        ax.text(0.02, 0.98, f"mean Δx {mx:+.1f} m, mean Δy {my:+.1f} m\nRMSE$_r$ {rr:.1f} m",
                transform=ax.transAxes, va="top", fontsize=10,
                bbox=dict(fc="white", ec=CORNER, boxstyle="round,pad=0.3"))
        ax.set_title(title); ax.set_xlim(-200, 4300); ax.set_ylim(-200, 4500)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Error vectors at 20 checkpoints (arrows 100× actual length)", fontsize=12, color=NAVY)
    fig.tight_layout()
    save(fig, f"{OUT}/error-vectors.png")
    return pts, panels


def monte_carlo_flood():
    rng = np.random.default_rng(2026)
    n = 200
    x = np.linspace(0, 1000, n); y = np.linspace(0, 1000, n)
    X, Y = np.meshgrid(x, y)
    stream_y = 500 + 120 * np.sin(X / 160)
    dist = np.abs(Y - stream_y)
    dem = 0.8 + 3.0 * (dist / 500) ** 1.3 + 0.004 * (1000 - X) * 0.25
    # gentle bumps
    for _ in range(12):
        cx, cy = rng.uniform(0, 1000, 2); r = rng.uniform(60, 160); h = rng.uniform(-0.4, 0.6)
        dem += h * np.exp(-((X - cx) ** 2 + (Y - cy) ** 2) / (2 * r ** 2))
    level, sd, runs = 2.0, 0.25, 200
    # spatially correlated error: smooth white noise with a box filter
    def smooth_noise():
        z = rng.normal(0, 1, (n + 8, n + 8))
        k = np.ones(9) / 9
        z = np.apply_along_axis(lambda r: np.convolve(r, k, "valid"), 1, z)
        z = np.apply_along_axis(lambda c: np.convolve(c, k, "valid"), 0, z)
        return z / z.std()
    count = np.zeros_like(dem); areas = []
    for _ in range(runs):
        wet = (dem + sd * smooth_noise()) < level
        count += wet; areas.append(wet.mean() * 100)
    prob = count / runs * 100
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(11, 5.0))
    a1.imshow(dem, origin="lower", cmap="gist_earth", vmin=-2, vmax=6, extent=[0, 1000, 0, 1000])
    a1.contour(X, Y, dem, levels=[level], colors=NAVY, linewidths=1.8)
    a1.set_title("DEM and the 2 m flood line"); a1.set_xticks([]); a1.set_yticks([])
    cmap = LinearSegmentedColormap.from_list("flood", ["white", WATER, BLUE, NAVY])
    im = a2.imshow(prob, origin="lower", cmap=cmap, vmin=0, vmax=100, extent=[0, 1000, 0, 1000])
    a2.set_title("Share of 200 runs flooded"); a2.set_xticks([]); a2.set_yticks([])
    cb = fig.colorbar(im, ax=a2, fraction=0.046, pad=0.03); cb.set_label("percent of runs")
    ins = a2.inset_axes([0.04, 0.06, 0.34, 0.25])
    ins.hist(areas, bins=15, color=PINE)
    ins.set_title("Flooded area, % of map", fontsize=8.5, pad=2)
    ins.tick_params(labelsize=7.5); ins.set_yticks([])
    from matplotlib.ticker import MaxNLocator; ins.xaxis.set_major_locator(MaxNLocator(4))
    ins.set_facecolor((1, 1, 1, 0.9))
    fig.tight_layout()
    save(fig, f"{OUT}/monte-carlo-flood.png")
    print(f"flooded area {min(areas):.1f} to {max(areas):.1f} %")


if __name__ == "__main__":
    error_vectors()
    monte_carlo_flood()
