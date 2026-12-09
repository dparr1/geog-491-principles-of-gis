"""Diagrams for Chapter 14, Spatial Diffusion and Spread Modeling (images/spatial-diffusion/).

Run from the repository root:  python3 scripts/figures/spatial_diffusion.py
Needs matplotlib and numpy. Everything is simulated with fixed seeds: a
Hagerstrand-style Monte Carlo model with his 5 x 5 mean information field on a
made-up grid, and a deterministic spatial SIR model on a made-up region with
two cities. The numbers quoted in the chapter are printed as the script runs.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap, LinearSegmentedColormap, BoundaryNorm
from matplotlib.patches import Ellipse, FancyArrowPatch

OUT = "images/spatial-diffusion"
os.makedirs(OUT, exist_ok=True)

ADOPT = LinearSegmentedColormap.from_list("adopt", ["white", SAND, GINKGO, POPLAR, CLAY, BERRY])
ADOPT.set_bad(WATER)

# ---------------------------------------------------------------------------
# 1. Types of diffusion (schematic)
# ---------------------------------------------------------------------------
rng = np.random.default_rng(14)
T_COLORS = [NAVY, PINE, BLUE]
fig, axes = plt.subplots(1, 3, figsize=(12, 4.3))

# (a) contagious expansion: rings outward from one place
ax = axes[0]
pts = rng.uniform(-1, 1, (260, 2))
d = np.hypot(*pts.T)
for k, (lo, hi) in enumerate([(0, 0.28), (0.28, 0.55), (0.55, 0.82)]):
    m = (d >= lo) & (d < hi)
    ax.scatter(*pts[m].T, s=22, color=T_COLORS[k], label=f"Time {k + 1}", zorder=3)
ax.scatter(*pts[d >= 0.82].T, s=22, facecolor="white", edgecolor=CORNER, zorder=3, label="Not yet")
ax.set_title("Contagious expansion")
ax.text(0, -1.22, "Spreads by contact to the nearest places", ha="center", fontsize=10, color=BASIN)

# (b) hierarchical expansion: city to cities to towns
ax = axes[1]
big = np.array([[0.0, 0.0]])
mid = np.array([[-0.65, 0.55], [0.7, 0.45], [0.1, -0.75]])
small = np.vstack([m + rng.uniform(-0.28, 0.28, (4, 2)) for m in mid] + [rng.uniform(-1, 1, (6, 2))])
for a in mid:
    ax.add_patch(FancyArrowPatch(big[0], a, arrowstyle="-|>", mutation_scale=12, color=BASIN, lw=1, shrinkA=14, shrinkB=10, zorder=2))
for s in small[:12]:
    a = mid[np.argmin(np.hypot(*(mid - s).T))]
    ax.add_patch(FancyArrowPatch(a, s, arrowstyle="-|>", mutation_scale=8, color=CORNER, lw=0.8, shrinkA=8, shrinkB=5, zorder=1))
ax.scatter(*big.T, s=520, color=NAVY, zorder=3)
ax.scatter(*mid.T, s=220, color=PINE, zorder=3)
ax.scatter(*small[:12].T, s=60, color=BLUE, zorder=3)
ax.scatter(*small[12:].T, s=60, facecolor="white", edgecolor=CORNER, zorder=3)
ax.set_title("Hierarchical expansion")
ax.text(0, -1.22, "Jumps from large places to smaller ones", ha="center", fontsize=10, color=BASIN)

# (c) relocation: the group moves and leaves the old place behind
ax = axes[2]
centers = [(-0.62, -0.35), (0.0, 0.2), (0.62, -0.1)]
blob = rng.normal(0, 0.12, (18, 2))
for k, c in enumerate(centers):
    p = blob + c
    if k < 2:
        ax.scatter(*p.T, s=22, facecolor="white", edgecolor=T_COLORS[k], zorder=3)
        ax.add_patch(FancyArrowPatch(c, centers[k + 1], arrowstyle="-|>", mutation_scale=14, color=BASIN, lw=1.2, shrinkA=22, shrinkB=22))
    else:
        ax.scatter(*p.T, s=22, color=T_COLORS[k], zorder=3)
    ax.text(c[0], c[1] + 0.33, f"Time {k + 1}", ha="center", fontsize=10, color=T_COLORS[k])
ax.set_title("Relocation")
ax.text(0, -1.22, "Carriers move; earlier places are left empty", ha="center", fontsize=10, color=BASIN)

for ax in axes:
    ax.set_xlim(-1.15, 1.15); ax.set_ylim(-1.35, 1.15); ax.set_aspect("equal"); ax.axis("off")
h, l = axes[0].get_legend_handles_labels()
fig.legend(h, l, loc="lower center", bbox_to_anchor=(0.5, 0.0), ncol=4, frameon=False, fontsize=10)
save(fig, f"{OUT}/diffusion-types.png")

# ---------------------------------------------------------------------------
# 2. Hagerstrand Monte Carlo simulation with his 5 x 5 MIF
# ---------------------------------------------------------------------------
HAGERSTRAND = np.array([
    [0.0096, 0.0140, 0.0168, 0.0140, 0.0096],
    [0.0140, 0.0301, 0.0547, 0.0301, 0.0140],
    [0.0168, 0.0547, 0.4432, 0.0547, 0.0168],
    [0.0140, 0.0301, 0.0547, 0.0301, 0.0140],
    [0.0096, 0.0140, 0.0168, 0.0140, 0.0096]])
print("MIF sums to", HAGERSTRAND.sum().round(4))
FLAT = np.full((5, 5), 1 / 25)


def simulate(households, mif, gens, start, seed):
    """Each adopter tells one person a generation; the MIF picks the cell;
    a random household there adopts if it has not already. Same rules as the lab."""
    rng = np.random.default_rng(seed)
    nr, nc = households.shape
    adopters = np.zeros(households.shape, dtype=np.int32)
    for r, c, n in start:
        adopters[r, c] = n
    hist = [adopters.copy()]
    dr, dc = np.indices((5, 5)) - 2
    dr, dc, p = dr.ravel(), dc.ravel(), mif.ravel() / mif.sum()
    for _ in range(gens):
        sr, sc = np.nonzero(adopters)
        n = adopters[sr, sc]
        sr, sc = np.repeat(sr, n), np.repeat(sc, n)
        k = rng.choice(25, size=sr.size, p=p)
        tr, tc = sr + dr[k], sc + dc[k]
        keep = (tr >= 0) & (tr < nr) & (tc >= 0) & (tc < nc)
        tr, tc = tr[keep], tc[keep]
        new = adopters.copy()
        cells, counts = np.unique(tr * nc + tc, return_counts=True)
        for cell, m in zip(cells, counts):
            r, c = divmod(int(cell), nc)
            h = households[r, c]
            if h == 0:
                continue
            hit = rng.integers(0, h, size=m)
            new[r, c] += np.unique(hit[hit >= adopters[r, c]]).size
        adopters = new
        hist.append(adopters.copy())
    return np.array(hist)


N = 31
rows, cols = np.indices((N, N))
land_rng = np.random.default_rng(1953)
hh = land_rng.poisson(30, (N, N)).astype(np.int32)
lake = ((rows - 12) / 2.6) ** 2 + ((cols - 21) / 3.6) ** 2 <= 1      # a lake northeast of the start
hh[lake] = 0
START = ((15, 15, 3),)
GENS = 34
hist = simulate(hh, HAGERSTRAND, GENS, START, seed=7)
share_cell = np.where(hh > 0, hist / np.maximum(hh, 1), np.nan)
total = hh.sum()
curve = hist.sum(axis=(1, 2)) / total
print("households", total, "; share adopted by gen:", np.round(curve[[5, 8, 10, 14, 15, 20, 25, 26, 30, 34]], 3))

fig = plt.figure(figsize=(12, 7.6))
gs = fig.add_gridspec(2, 3, wspace=0.12, hspace=0.22)
ax = fig.add_subplot(gs[0, 0])
ax.imshow(HAGERSTRAND, cmap=LinearSegmentedColormap.from_list("m", ["white", BLUE, NAVY]), vmin=0, vmax=0.12)
for i in range(5):
    for j in range(5):
        v = HAGERSTRAND[i, j]
        ax.text(j, i, f"{v:.4f}", ha="center", va="center", fontsize=8.5,
                color="white" if v > 0.05 else NAVY)
ax.set_xticks([]); ax.set_yticks([])
ax.set_title("Mean information field")
ax.set_xlabel("Center cell = the teller; 5 x 5 cells", fontsize=9.5)
panels = [(8, gs[0, 1]), (14, gs[0, 2]), (20, gs[1, 0]), (26, gs[1, 1])]
for g, spec in panels:
    ax = fig.add_subplot(spec)
    im = ax.imshow(np.ma.masked_invalid(share_cell[g]), cmap=ADOPT, vmin=0, vmax=1)
    pct = f"{curve[g] * 100:.1f}" if curve[g] < 0.1 else f"{curve[g] * 100:.0f}"
    ax.set_title(f"Generation {g}: {pct}% adopted")
    ax.set_xticks([]); ax.set_yticks([])
ax = fig.add_subplot(gs[1, 2])
first = np.where(hist[-1] > 0, (hist > 0).argmax(axis=0), -1).astype(float)
first[hh == 0] = np.nan
first[first < 0] = np.nan
cm = LinearSegmentedColormap.from_list("f", [NAVY, PINE, BLUE, DOGWOOD, SAND])
im2 = ax.imshow(np.ma.masked_invalid(first), cmap=cm, vmin=0, vmax=GENS)
ax.imshow(np.ma.masked_where(~lake, np.ones_like(first)), cmap=ListedColormap([WATER]))
cs = ax.contour(np.where(np.isnan(first), GENS + 1, first), levels=[5, 10, 15, 20], colors=NAVY, linewidths=0.9)
ax.clabel(cs, fmt="%d", fontsize=8)
ax.set_title("The front: generation of first adopter")
ax.set_xticks([]); ax.set_yticks([])
cax = fig.add_axes([0.92, 0.55, 0.012, 0.3])
cb = fig.colorbar(im, cax=cax); cb.set_label("Share of households adopted")
cax2 = fig.add_axes([0.92, 0.13, 0.012, 0.3])
cb2 = fig.colorbar(im2, cax=cax2); cb2.set_label("Generation")
save(fig, f"{OUT}/hagerstrand-simulation.png")

# ---------------------------------------------------------------------------
# 3. S-shaped adoption curves from repeated runs
# ---------------------------------------------------------------------------
runs = {"Hägerstrand MIF": (HAGERSTRAND, PINE), "Flat MIF (no distance decay)": (FLAT, POPLAR)}
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.4))
for name, (mif, col) in runs.items():
    curves, news = [], []
    for seed in range(20):
        h = simulate(hh, mif, GENS, START, seed=100 + seed)
        c = h.sum(axis=(1, 2)) / total
        curves.append(c); news.append(np.diff(h.sum(axis=(1, 2)), prepend=0))
        a1.plot(c, color=col, alpha=0.25, lw=0.8)
    curves = np.array(curves)
    half = [int(np.argmax(c >= 0.5)) for c in curves]
    print(name, "gen to 50%: mean", np.mean(half), "range", min(half), max(half))
    a1.plot(curves.mean(0), color=col, lw=2.4, label=name)
    a2.plot(np.mean(news, 0), color=col, lw=2.4, label=name)
a1.axhline(0.5, color=CORNER, lw=0.8, ls="--")
a1.set_xlabel("Generation"); a1.set_ylabel("Share of households adopted")
a1.set_title("Cumulative adopters, 20 runs each")
a1.legend(frameon=False, loc="upper left")
a2.set_xlabel("Generation"); a2.set_ylabel("New adopters in the generation")
a2.set_title("New adopters per generation (mean of 20 runs)")
for ax in (a1, a2):
    ax.spines[["top", "right"]].set_visible(False)
    ax.set_xlim(0, GENS)
save(fig, f"{OUT}/adoption-curves.png")

# ---------------------------------------------------------------------------
# 4. Spatial SIR on a grid: two cities, with and without a commuting link
# ---------------------------------------------------------------------------
M = 40
r, c = np.indices((M, M))
pop = 400 + 20000 * np.exp(-((r - 9) ** 2 + (c - 9) ** 2) / (2 * 2.2 ** 2)) \
          + 14000 * np.exp(-((r - 30) ** 2 + (c - 31) ** 2) / (2 * 2.0 ** 2))
coreA = np.hypot(r - 9, c - 9) <= 3
coreB = np.hypot(r - 30, c - 31) <= 3
BETA, GAMMA, MIX, DAYS = 0.40, 0.10, 0.40, 220
print("SIR R0 =", BETA / GAMMA)


def neighbor_mean(x):
    p = np.pad(x, 1, mode="edge")
    return (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:]) / 4


def sir(link):
    S, I, R = pop.copy(), np.zeros_like(pop), np.zeros_like(pop)
    I[coreA] = 2.0; S -= I
    out = []
    for t in range(DAYS + 1):
        prev = I / pop
        lam = BETA * ((1 - MIX) * prev + MIX * neighbor_mean(prev))
        pa, pb = I[coreA].sum() / pop[coreA].sum(), I[coreB].sum() / pop[coreB].sum()
        lam[coreA] += BETA * link * pb
        lam[coreB] += BETA * link * pa
        out.append((S.copy(), I.copy(), R.copy()))
        new_inf = S * (1 - np.exp(-lam))
        new_rec = GAMMA * I
        S, I, R = S - new_inf, I + new_inf - new_rec, R + new_rec
    return out


linked, unlinked = sir(0.03), sir(0.0)
pkB_l = int(np.argmax([o[1][coreB].sum() for o in linked]))
pkB_u = int(np.argmax([o[1][coreB].sum() for o in unlinked]))
pkA = int(np.argmax([o[1][coreA].sum() for o in linked]))
print("peak day city A", pkA, "; city B with link", pkB_l, "without", pkB_u)
print("final share ever infected (linked):", round(linked[-1][2].sum() / pop.sum(), 3))

fig = plt.figure(figsize=(12, 7.4))
gs = fig.add_gridspec(2, 4, height_ratios=[1, 0.95], hspace=0.32, wspace=0.08)
INF = LinearSegmentedColormap.from_list("inf", ["white", SAND, POPLAR, CLAY, BERRY])
days = [30, 45, 100, 160]
for k, t in enumerate(days):
    ax = fig.add_subplot(gs[0, k])
    im = ax.imshow(linked[t][1] / pop * 100, cmap=INF, vmin=0, vmax=30)
    ax.contour(pop, levels=[5000], colors=NAVY, linewidths=0.8)
    ax.set_title(f"Day {t}")
    ax.set_xticks([]); ax.set_yticks([])
    if k == 0:
        ax.text(9, 9, "A", ha="center", va="center", fontsize=10, color=NAVY, weight="bold")
        ax.text(31, 30, "B", ha="center", va="center", fontsize=10, color=NAVY, weight="bold")
cax = fig.add_axes([0.92, 0.56, 0.012, 0.3])
cb = fig.colorbar(im, cax=cax); cb.set_label("Infectious (% of people)")
ax = fig.add_subplot(gs[1, :])
tt = np.arange(DAYS + 1)
tot = pop.sum()
ax.plot(tt, [o[0].sum() / tot for o in linked], color=BLUE, lw=2, label="Susceptible, whole region")
ax.plot(tt, [o[1].sum() / tot for o in linked], color=CLAY, lw=2, label="Infectious, whole region")
ax.plot(tt, [o[2].sum() / tot for o in linked], color=PINE, lw=2, label="Recovered, whole region")
ax.plot(tt, [o[1][coreB].sum() / pop[coreB].sum() for o in linked], color=BERRY, lw=1.6, ls="--", label="Infectious in city B, with commuting link")
ax.plot(tt, [o[1][coreB].sum() / pop[coreB].sum() for o in unlinked], color=BASIN, lw=1.6, ls=":", label="Infectious in city B, no link")
ax.set_xlabel("Day"); ax.set_ylabel("Share of people")
ax.set_xlim(0, DAYS); ax.set_ylim(0, 1)
ax.spines[["top", "right"]].set_visible(False)
ax.legend(frameon=False, fontsize=9, loc="center right")
save(fig, f"{OUT}/spatial-sir.png")
