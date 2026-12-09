"""Diagrams for Chapter 15, Hydrologic Modeling (images/hydrology/).

Run from the repository root:  python3 scripts/figures/hydrology.py
Needs matplotlib and numpy. Terrain is synthetic; every statistic is computed
with a priority-flood fill and D8 flow routing written here.
"""
import os, sys, heapq
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle, FancyArrowPatch
from matplotlib.colors import LightSource

OUT = "images/hydrology"
os.makedirs(OUT, exist_ok=True)
NB = [(-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1), (-1, -1)]


def fill(z, eps=1e-4):
    """Priority-flood fill from the edges, with a tiny gradient across flats."""
    n, m = z.shape
    f = z.copy(); done = np.zeros(z.shape, bool); h = []
    for i in range(n):
        for j in range(m):
            if i in (0, n - 1) or j in (0, m - 1):
                heapq.heappush(h, (z[i, j], i, j)); done[i, j] = True
    while h:
        e, i, j = heapq.heappop(h)
        for di, dj in NB:
            a, b = i + di, j + dj
            if 0 <= a < n and 0 <= b < m and not done[a, b]:
                done[a, b] = True
                f[a, b] = max(f[a, b], e + eps)
                heapq.heappush(h, (f[a, b], a, b))
    return f


def d8(f, cs=1.0):
    """Steepest-descent neighbor index for each cell (-1 flows off the edge)."""
    n, m = f.shape
    to = -np.ones(f.shape, int)
    for i in range(n):
        for j in range(m):
            best, k = 0.0, -1
            for di, dj in NB:
                a, b = i + di, j + dj
                if 0 <= a < n and 0 <= b < m:
                    s = (f[i, j] - f[a, b]) / (cs * (1.4142 if di and dj else 1))
                    if s > best:
                        best, k = s, a * m + b
            to[i, j] = k
    return to


def accumulate(f, to):
    acc = np.ones(f.size)
    for idx in np.argsort(-f, axis=None):
        t = to.flat[idx]
        if t >= 0:
            acc[t] += acc[idx]
    return acc.reshape(f.shape)


# 1. D8 on a small grid
E = np.array([[78, 72, 69, 71, 58],
              [74, 67, 56, 49, 46],
              [69, 53, 44, 37, 38],
              [64, 58, 55, 22, 31],
              [68, 61, 47, 21, 16]], float)
to = d8(E); acc = accumulate(E, to) - 1  # cells upstream, as Flow Accumulation counts
fig, axs = plt.subplots(1, 2, figsize=(10, 5.2))
for k, ax in enumerate(axs):
    for i in range(5):
        for j in range(5):
            stream = k == 1 and acc[i, j] >= 4
            ax.add_patch(Rectangle((j, 4 - i), 1, 1, facecolor=BLUE if stream else "white",
                                   alpha=0.55 if stream else 1, edgecolor=CORNER, lw=1))
            if k == 0:
                ax.text(j + 0.5, 4 - i + 0.72, f"{E[i, j]:.0f}", ha="center", va="center", fontsize=10, color=BASIN)
                t = to[i, j]
                if t >= 0:
                    a, b = divmod(t, 5)
                    dx, dy = (b - j) * 0.32, -(a - i) * 0.32
                    ax.add_patch(FancyArrowPatch((j + 0.5 - dx / 2, 4 - i + 0.38 - dy / 2),
                                                 (j + 0.5 + dx / 2, 4 - i + 0.38 + dy / 2),
                                                 arrowstyle="-|>", mutation_scale=12, color=NAVY, lw=1.6))
                else:
                    ax.text(j + 0.5, 4 - i + 0.33, "out", ha="center", va="center", fontsize=9, color=CLAY, fontweight="bold")
            else:
                ax.text(j + 0.5, 4 - i + 0.5, f"{acc[i, j]:.0f}", ha="center", va="center", fontsize=13,
                        fontweight="bold" if stream else "normal", color=NAVY)
    ax.set_xlim(-0.05, 5.05); ax.set_ylim(-0.05, 5.05); ax.set_aspect("equal"); ax.axis("off")
axs[0].set_title("Elevation (m) and D8 flow direction")
axs[1].set_title("Flow accumulation (cells upstream)")
save(fig, f"{OUT}/d8.png")
print("outlet accumulation", acc[4, 4], "stream cells", int((acc >= 4).sum()))

# 2. Synthetic watershed, 10 m cells over 2 km
rng = np.random.default_rng(15)
n, cs = 200, 10.0
y, x = np.mgrid[0:n, 0:n] * cs
def noise(scale, amp):
    k = np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2
    spec = np.exp(-k * (scale ** 2) * 20) * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    r = np.real(np.fft.ifft2(spec)); return amp * (r - r.mean()) / r.std()
def fractal(beta, amp):
    k = np.sqrt(np.fft.fftfreq(n)[:, None] ** 2 + np.fft.fftfreq(n)[None, :] ** 2)
    k[0, 0] = 1
    spec = k ** (-beta / 2) * (rng.normal(size=(n, n)) + 1j * rng.normal(size=(n, n)))
    spec[0, 0] = 0
    r = np.real(np.fft.ifft2(spec)); return amp * (r - r.mean()) / r.std()
cx = 1000 + 150 * np.sin(y / 400)
dem = 90 + 0.03 * (2000 - y) + 40 * (np.sqrt((x - cx) ** 2 + 60 ** 2) / 1000) ** 1.2 + fractal(3.2, 6)
filled = fill(dem)
print("cells raised by fill", int((filled - dem > 0.01).sum()), "max depth", round(float((filled - dem).max()), 2))
to = d8(filled, cs); acc = accumulate(filled, to)
# watershed of the bottom-edge cell with the largest accumulation
out = (n - 1) * n + int(np.argmax(acc[n - 1]))
ws = np.zeros(n * n, bool); ws[out] = True
for idx in np.argsort(filled, axis=None):  # low to high: downstream cells are decided first
    t = to.flat[idx]
    if t >= 0 and ws[t]:
        ws[idx] = True
ws = ws.reshape(n, n)
print("watershed km2", round(ws.sum() * cs * cs / 1e6, 2))
ls = LightSource(azdeg=315, altdeg=45)
hs = ls.hillshade(dem, vert_exag=2.5, dx=cs, dy=cs)
ths = [200, 1000, 5000]
fig, axs = plt.subplots(1, 3, figsize=(13.5, 4.9))
lengths = []
for ax, th in zip(axs, ths):
    ax.imshow(hs, cmap="gray", vmin=0, vmax=1, origin="upper", extent=[0, 2, 0, 2])
    ax.imshow(np.where(ws, np.nan, 1.0), cmap="binary", vmin=0, vmax=1.6, alpha=0.55, origin="upper", extent=[0, 2, 0, 2])
    ax.contour(ws.astype(float), levels=[0.5], colors=[NAVY], linewidths=1.2, origin="upper", extent=[0, 2, 0, 2])
    s = (acc >= th) & ws
    ii, jj = np.nonzero(s)
    L = 0.0
    for i, j in zip(ii, jj):
        t = to[i, j]
        if t >= 0:
            a, b = divmod(t, n)
            if s[a, b]:
                L += cs * (1.4142 if (a != i and b != j) else 1)
                ax.plot([j * cs / 1000 + 0.005, b * cs / 1000 + 0.005], [2 - i * cs / 1000 - 0.005, 2 - a * cs / 1000 - 0.005],
                        color=BLUE, lw=0.8 + 2.4 * min(acc[i, j] / 15000, 1), solid_capstyle="round")
    lengths.append(L / 1000)
    area = th * cs * cs / 1e6
    ax.set_title(f"Threshold {th:,} cells ({area:g} km²)")
    ax.text(0.96, 0.05, f"{L/1000:.1f} km of stream", transform=ax.transAxes, ha="right", fontsize=11, color=NAVY,
            bbox=dict(facecolor="white", edgecolor="none", alpha=0.85, pad=3))
    ax.set_xticks([]); ax.set_yticks([])
save(fig, f"{OUT}/stream-thresholds.png")
print("stream km", [round(v, 1) for v in lengths], "max acc", int(acc.max()))

# 3. Height above nearest drainage along a valley cross-section
xs = np.linspace(-400, 400, 801)
ground = 9 * (np.abs(xs) / 400) ** 1.4 + 1.2 * np.sin(xs / 37) + 0.015 * xs + 2.5 - 2.6 * np.exp(-(xs / 9) ** 2)
ground -= ground[np.abs(xs) < 5].min()
fig, ax = plt.subplots(figsize=(10, 4.6))
for lvl, col, lab in [(4, BLUE, "Water 4 m above the channel"), (2, DUSK, "Water 2 m above the channel")]:
    wet = ground < lvl
    ax.fill_between(xs, ground, lvl, where=wet, color=col, alpha=0.35, label=lab, interpolate=True)
    print("share of section under", lvl, "m:", round(float(wet.mean()), 2))
ax.fill_between(xs, -2, ground, color=LAND, edgecolor=BASIN, lw=1.2)
ax.axhline(0, color=BASIN, ls=":", lw=1)
for bx in (-230, 120, 260):
    gy = np.interp(bx, xs, ground)
    ax.add_patch(Rectangle((bx - 12, gy), 24, 3.5, facecolor=CORNER, edgecolor=NAVY, lw=1))
    ax.text(bx, gy + 4.2, f"HAND {gy:.1f} m", ha="center", va="bottom", fontsize=10, color=NAVY)
ax.annotate("Stream channel (HAND = 0)", (0, 0.1), (90, -1.1), ha="left", va="center", fontsize=10, color=NAVY,
            arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=0.8))
ax.set_xlim(-400, 400); ax.set_ylim(-2, 20)
ax.set_xlabel("Distance across the valley (m)"); ax.set_ylabel("Height above the channel (m)")
ax.spines[["top", "right"]].set_visible(False)
ax.legend(loc="upper left", frameon=False, fontsize=10)
save(fig, f"{OUT}/hand.png")
