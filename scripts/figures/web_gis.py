"""Diagrams for Chapter 19, Cartography and Web GIS for Analysis (images/web-gis/).

Run from the repository root:  python3 scripts/figures/web_gis.py
Needs matplotlib and numpy. The hexagon "tracts" and their values are synthetic;
class breaks (including Jenks natural breaks) are computed here.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import RegularPolygon, Patch
from matplotlib.colors import LinearSegmentedColormap

OUT = "images/web-gis"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(19)

# Hexagon grid of made-up tracts
cols, rows = 13, 11
r = 1.0
cx, cy = [], []
for i in range(rows):
    for j in range(cols):
        cx.append(j * 1.5 * r)
        cy.append(i * np.sqrt(3) * r + (np.sqrt(3) / 2 * r if j % 2 else 0))
cx, cy = np.array(cx), np.array(cy)
# Travel time to a clinic, in minutes: short near two towns, long in the corners, skewed
d1 = np.hypot(cx - 6, cy - 7); d2 = np.hypot(cx - 15, cy - 13)
val = np.minimum(d1, d2) * 3.2 + rng.gamma(2, 1.8, len(cx))
val = np.round(val, 1)

def jenks(x, k):
    x = np.sort(x); n = len(x)
    mat1 = np.zeros((n + 1, k + 1)); mat2 = np.full((n + 1, k + 1), np.inf)
    mat1[1, 1:] = 1; mat2[1, 1:] = 0
    for l in range(2, n + 1):
        s1 = s2 = w = 0.0
        for m in range(1, l + 1):
            i3 = l - m + 1; v = x[i3 - 1]
            s2 += v * v; s1 += v; w += 1
            var = s2 - s1 * s1 / w
            if i3 > 1:
                for j in range(2, k + 1):
                    if mat2[l, j] >= var + mat2[i3 - 1, j - 1]:
                        mat1[l, j] = i3; mat2[l, j] = var + mat2[i3 - 1, j - 1]
        mat1[l, 1] = 1; mat2[l, 1] = var
    breaks = [x[-1]]; kk = n
    for j in range(k, 1, -1):
        idx = int(mat1[kk, j]) - 2
        breaks.append(x[idx]); kk = int(mat1[kk, j]) - 1
    return sorted(breaks)

k = 5
lo, hi = val.min(), val.max()
schemes = {
    "Equal interval": list(np.linspace(lo, hi, k + 1)[1:]),
    "Quantile": list(np.quantile(val, np.linspace(0, 1, k + 1)[1:])),
    "Natural breaks (Jenks)": jenks(val, k),
    "Meaningful breaks": [10, 15, 20, 30, hi],
}
seq = [SAND, GINKGO, POPLAR, CLAY, BERRY]
fig, axes = plt.subplots(1, 4, figsize=(14, 4.4))
for ax, (name, br) in zip(axes, schemes.items()):
    cls = np.searchsorted(np.array(br) - 1e-9, val)
    cls = np.clip(cls, 0, k - 1)
    for x, y, c in zip(cx, cy, cls):
        ax.add_patch(RegularPolygon((x, y), 6, radius=r, orientation=np.pi / 6, facecolor=seq[c], edgecolor="white", lw=0.6))
    ax.set_xlim(-1.2, cx.max() + 1.2); ax.set_ylim(-1.2, cy.max() + 1.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(name, fontsize=11, color=NAVY)
    edges = [lo] + list(br)
    labels = [f"{edges[i]:.0f} to {edges[i+1]:.0f}" for i in range(k)]
    counts = np.bincount(cls, minlength=k)
    ax.legend(handles=[Patch(facecolor=seq[i], label=f"{labels[i]}  ({counts[i]})") for i in range(k)],
              loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=8.5,
              title="Minutes (tracts)", title_fontsize=8.5, handlelength=1.2, columnspacing=0.8)
    print(name, [round(b, 1) for b in br], counts.tolist(), "share red+purple", round((cls >= 3).mean() * 100))
fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.25, wspace=0.08)
save(fig, f"{OUT}/classification.png")

# Mapping uncertainty: estimate alone vs estimate with reliability
est = np.round(np.clip(18 + 0.9 * (cy - 9) + rng.normal(0, 3, len(cx)), 3, 40), 1)   # percent of households without a car
hh = rng.lognormal(6.6, 1.3, len(cx))                     # households in each tract (made up)
cv = 380 / np.sqrt(hh) * np.sqrt(20 / est)                  # coefficient of variation, percent
moe = cv / 100 * est * 1.645
rel = np.where(cv < 12, 0, np.where(cv <= 40, 1, 2))
print("CV range", round(cv.min(), 1), round(cv.max(), 1), "classes", np.bincount(rel, minlength=3).tolist())
ebr = [10, 15, 20, 25, 100]
ecls = np.clip(np.searchsorted(ebr, est, side="right"), 0, 4)
blues = [WATER, "#A9CDE6", BLUE, "#2B6FA8", NAVY]
fig, axes = plt.subplots(1, 2, figsize=(11, 5.2))
for ax, title in zip(axes, ["Estimate only", "Estimate with reliability"]):
    for i, (x, y) in enumerate(zip(cx, cy)):
        face, hatch = blues[ecls[i]], None
        if title.endswith("reliability"):
            if rel[i] == 1:
                hatch = ".."
            elif rel[i] == 2:
                face, hatch = "white", "////"
        ax.add_patch(RegularPolygon((x, y), 6, radius=r, orientation=np.pi / 6, facecolor=face, edgecolor="white", lw=0.6))
        if hatch:
            ax.add_patch(RegularPolygon((x, y), 6, radius=r * 0.97, orientation=np.pi / 6, facecolor="none",
                                        edgecolor=FOG if (hatch == ".." and ecls[i] >= 3) else BASIN, hatch=hatch, lw=0))
    ax.set_xlim(-1.2, cx.max() + 1.2); ax.set_ylim(-1.2, cy.max() + 1.2); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(title, fontsize=11.5, color=NAVY)
elabels = ["Under 10%", "10 to 15%", "15 to 20%", "20 to 25%", "25% or more"]
axes[0].legend(handles=[Patch(facecolor=blues[i], label=elabels[i]) for i in range(5)], loc="upper center",
               bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=9, title="Households without a car", title_fontsize=9)
axes[1].legend(handles=[Patch(facecolor=BLUE, label="High (CV under 12%)"),
                        Patch(facecolor=BLUE, edgecolor=BASIN, hatch="..", label="Medium (12 to 40%)"),
                        Patch(facecolor="white", edgecolor=BASIN, hatch="////", label="Low (over 40%), not shown")],
               loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=3, frameon=False, fontsize=9, title="Reliability", title_fontsize=9)
fig.subplots_adjust(left=0.01, right=0.99, top=0.93, bottom=0.17, wspace=0.05)
save(fig, f"{OUT}/uncertainty.png")
