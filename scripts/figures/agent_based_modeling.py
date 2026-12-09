"""Diagrams for Chapter 15, Agent-Based Modeling (images/agent-based-modeling/).

Run from the repository root:  python3 scripts/figures/agent_based_modeling.py
Needs matplotlib and numpy. Every figure comes from runs of Schelling's
segregation model written here, the same code as the Chapter 15 lab. The grid
and the two groups are made up; the polygons are the lab's simulated blocks
(exercises/data/GEOG491_Ch15_schelling_blocks.zip), not real blocks.
"""
import os, sys, csv, io, json, zipfile
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import ListedColormap
from matplotlib.patches import Polygon as MplPolygon, Patch
from matplotlib.collections import PatchCollection

OUT = "images/agent-based-modeling"
os.makedirs(OUT, exist_ok=True)
CMAP = ListedColormap(["white", BLUE, POPLAR])     # empty, group A, group B


# The model (same as the lab) --------------------------------------------------
def make_state(n, empty=0.1, seed=0):
    rng = np.random.default_rng(seed)
    n_empty = round(n * empty)
    n_a = (n - n_empty) // 2
    s = np.array([-1] * n_empty + [0] * n_a + [1] * (n - n_empty - n_a))
    return rng.permutation(s), rng

def grid_neighbors(rows, cols):
    idx = np.arange(rows * cols).reshape(rows, cols)
    pad = np.pad(idx, 1, constant_values=rows * cols)
    offsets = [(-1, -1), (-1, 0), (-1, 1), (0, -1), (0, 1), (1, -1), (1, 0), (1, 1)]
    return np.stack([pad[1 + r:1 + r + rows, 1 + c:1 + c + cols].ravel() for r, c in offsets], axis=1)

def similarity(s, nb):
    ns = np.append(s, -1)[nb]
    like = (ns == s[:, None]).sum(axis=1)
    occupied = (ns >= 0).sum(axis=1)
    with np.errstate(invalid="ignore", divide="ignore"):
        f = like / occupied
    f[(s < 0) | (occupied == 0)] = np.nan
    return f

def run(s, nb, threshold, rng, max_steps=100):
    s = s.copy()
    history = [s.copy()]
    for step in range(max_steps):
        unhappy = np.where(similarity(s, nb) < threshold)[0]
        if len(unhappy) == 0:
            break
        movers = s[unhappy]
        s[unhappy] = -1
        open_sites = rng.permutation(np.where(s < 0)[0])
        s[open_sites[:len(movers)]] = movers
        history.append(s.copy())
    return s, history

def summary(s, nb, threshold):
    f = similarity(s, nb)
    return round(float(np.nanmean(f)), 3), int(np.sum(f < threshold))


# 1. Start and end states on a grid ---------------------------------------------
R = C = 50
nb = grid_neighbors(R, C)
start, rng = make_state(R * C, 0.1, seed=491)
end30, h30 = run(start, nb, 0.3, rng)
start2, rng2 = make_state(R * C, 0.1, seed=491)
end50, h50 = run(start2, nb, 0.5, rng2)
print("grid start", summary(start, nb, 0.3), "| T=0.3 end", summary(end30, nb, 0.3), len(h30) - 1,
      "steps | T=0.5 end", summary(end50, nb, 0.5), len(h50) - 1, "steps")
fig, axes = plt.subplots(1, 3, figsize=(11.5, 4.1))
panels = [(start, f"Random start\n{summary(start, nb, 0.3)[0]:.0%} like neighbors"),
          (end30, f"Threshold 30%, after {len(h30) - 1} steps\n{summary(end30, nb, 0.3)[0]:.0%} like neighbors"),
          (end50, f"Threshold 50%, after {len(h50) - 1} steps\n{summary(end50, nb, 0.5)[0]:.0%} like neighbors")]
for ax, (s, title) in zip(axes, panels):
    ax.imshow(s.reshape(R, C), cmap=CMAP, vmin=-1, vmax=1, interpolation="nearest")
    ax.set_title(title, fontsize=11.5)
    ax.set_xticks([]); ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_color(BASIN)
handles = [Patch(facecolor=BLUE, label="Group A"), Patch(facecolor=POPLAR, label="Group B"),
           Patch(facecolor="white", edgecolor=BASIN, label="Empty")]
fig.subplots_adjust(bottom=0.06)
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, 0.0))
save(fig, f"{OUT}/schelling-grid.png")


# 2. The same rules on polygons (the lab's simulated blocks) ---------------------
with zipfile.ZipFile("exercises/data/GEOG491_Ch15_schelling_blocks.zip") as z:
    blocks = json.loads(z.read("abm_blocks.json"))
    rows = list(csv.DictReader(io.StringIO(z.read("abm_block_neighbors.csv").decode())))
n = len(blocks["features"])
lists = {}
for r in rows:
    lists.setdefault(int(r["src_BLOCK_ID"]), []).append(int(r["nbr_BLOCK_ID"]))
nbp = np.full((n, max(len(v) for v in lists.values())), n)
for bid, ids in lists.items():
    nbp[bid - 1, :len(ids)] = np.array(ids) - 1
deg = np.array([len(lists[i + 1]) for i in range(n)])
ps, prng = make_state(n, 0.1, seed=15)
pe, ph = run(ps, nbp, 0.3, prng)
print("blocks", n, "neighbors min/mean/max", deg.min(), round(deg.mean(), 2), deg.max(),
      "| start", summary(ps, nbp, 0.3), "| end", summary(pe, nbp, 0.3), len(ph) - 1, "steps")
rings = [np.array(f["geometry"]["rings"][0]) / 1000.0 for f in blocks["features"]]
x0 = min(r[:, 0].min() for r in rings); y0 = min(r[:, 1].min() for r in rings)
fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.4))
for ax, s, title in [(axes[0], ps, f"Random start: {summary(ps, nbp, 0.3)[0]:.0%} like neighbors"),
                     (axes[1], pe, f"Threshold 30%, after {len(ph) - 1} steps: {summary(pe, nbp, 0.3)[0]:.0%}")]:
    cols = [["white", BLUE, POPLAR][v + 1] for v in s]
    pc = PatchCollection([MplPolygon(r - [x0, y0], closed=True) for r in rings],
                         facecolor=cols, edgecolor=BASIN, linewidth=0.3)
    ax.add_collection(pc)
    ax.set_xlim(0, 4.5); ax.set_ylim(0, 4.5); ax.set_aspect("equal")
    ax.set_title(title, fontsize=11.5)
    ax.set_xticks([0, 1, 2, 3, 4]); ax.set_yticks([0, 1, 2, 3, 4])
    ax.set_xlabel("km"); ax.tick_params(labelsize=9)
fig.legend(handles=handles, loc="lower center", ncol=3, frameon=False, bbox_to_anchor=(0.5, -0.03))
save(fig, f"{OUT}/schelling-blocks.png")


# 3. Repeated runs and a parameter sweep ------------------------------------------
fig, (a1, a2) = plt.subplots(1, 2, figsize=(11.5, 4.6), gridspec_kw={"width_ratios": [1, 1.25]})
for t, col in [(0.3, BLUE), (0.5, PINE), (0.8, CLAY)]:
    for seed in range(1, 11):
        s0, r0 = make_state(R * C, 0.1, seed)
        _, h = run(s0, nb, t, r0)
        a1.plot(range(len(h)), [summary(x, nb, t)[0] for x in h], color=col, lw=1.1, alpha=0.75,
                label=f"Threshold {t:.0%}" if seed == 1 else None)
a1.set_xlabel("Time step"); a1.set_ylabel("Mean share of like neighbors")
a1.set_ylim(0.45, 1.02); a1.set_xlim(0, 100)
a1.set_title("Ten runs at each of three thresholds")
a1.legend(frameon=False, fontsize=9.5, loc="center right")
thresholds = np.round(np.arange(0, 0.91, 0.05), 2)
means, sweep_print = [], []
for t in thresholds:
    vals = []
    for seed in range(1, 11):
        s0, r0 = make_state(R * C, 0.1, seed)
        s1, h = run(s0, nb, t, r0)
        vals.append(summary(s1, nb, t)[0])
    a2.scatter(np.full(10, t), vals, s=16, color=NAVY, alpha=0.45, edgecolor="none", zorder=3)
    means.append(np.mean(vals))
    sweep_print.append((float(t), round(float(np.mean(vals)), 3), min(vals), max(vals)))
a2.plot(thresholds, means, color=NAVY, lw=1.8, zorder=2, label="Mean of 10 runs")
a2.axvspan(0.725, 0.925, color=FOG, zorder=0)
a2.text(0.835, 1.01, "Too demanding:\nagents never\nsettle", ha="center", va="top", fontsize=8.5, color=BASIN)
a2.axhline(0.5, color=BASIN, lw=0.8, ls=":", zorder=1)
a2.text(0.45, 0.505, "random mixing", fontsize=8.5, color=BASIN, va="bottom")
a2.set_xlabel("Similarity threshold (share of like neighbors wanted)")
a2.set_ylabel("Final share of like neighbors")
a2.set_xlim(-0.02, 0.925); a2.set_ylim(0.45, 1.02)
a2.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0%}"))
a2.set_title("Parameter sweep: 10 runs per threshold")
a2.legend(frameon=False, fontsize=9.5, loc="upper left")
for ax in (a1, a2):
    ax.spines[["top", "right"]].set_visible(False)
print("sweep (threshold, mean, min, max):", sweep_print)
save(fig, f"{OUT}/schelling-sweep.png")
