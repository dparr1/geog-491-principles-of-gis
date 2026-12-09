"""Diagrams for Chapter 20, Ethics, Privacy, and GeoAI (images/ethics-geoai/).

Run from the repository root:  python3 scripts/figures/ethics_geoai.py
Needs matplotlib and numpy. Addresses, cases, and building footprints are
synthetic; re-identification rates and accuracy scores are computed here.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, Rectangle, Patch
from matplotlib.lines import Line2D

OUT = "images/ethics-geoai"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(20)

# 1. Donut geomasking and re-identification
# Addresses: a suburban street grid, houses every 30 m along streets 120 m apart, plus rural scatter
houses = []
for sy in np.arange(0, 1500, 120):
    for x in np.arange(0, 1500, 30):
        houses.append((x + rng.normal(0, 3), sy + 12 + rng.normal(0, 3)))
        houses.append((x + rng.normal(0, 3), sy - 12 + rng.normal(0, 3)))
H = np.array(houses)
H = H[rng.random(len(H)) < 0.8]
cases = H[rng.choice(len(H), 300, replace=False)]
cases = cases[(cases[:, 0] > 300) & (cases[:, 0] < 1200) & (cases[:, 1] > 300) & (cases[:, 1] < 1200)]

def mask(pts, rmin, rmax):
    ang = rng.uniform(0, 2 * np.pi, len(pts))
    rad = np.sqrt(rng.uniform(rmin ** 2, rmax ** 2, len(pts)))   # uniform over the donut's area
    return pts + np.c_[np.cos(ang), np.sin(ang)] * rad[:, None]

maxes = [10, 25, 50, 100, 150, 200, 300]
reid_rand, reid_donut, kmed = [], [], []
for m in maxes:
    for rmin, store in [(0, reid_rand), (m / 5, reid_donut)]:
        hits = []
        for rep in range(20):
            mp = mask(cases, rmin, m)
            d = np.hypot(*(mp[:, None, :] - H[None, :, :]).transpose(2, 0, 1))
            nearest = H[d.argmin(1)]
            hits.append(np.mean(np.hypot(*(nearest - cases).T) < 1e-6))
        store.append(np.mean(hits) * 100)
    dd = np.hypot(*(cases[:, None, :] - H[None, :, :]).transpose(2, 0, 1))
    kmed.append(int(np.median((dd <= m).sum(1))))
print("max", maxes); print("random %", np.round(reid_rand, 1)); print("donut %", np.round(reid_donut, 1)); print("median k", kmed)

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.4), gridspec_kw=dict(width_ratios=[1, 1.15]))
c0 = cases[np.argmin(np.hypot(*(cases - [750, 750]).T))]
win = 330
sel = (np.abs(H[:, 0] - c0[0]) < win) & (np.abs(H[:, 1] - c0[1]) < win)
for sy in np.arange(0, 1500, 120):
    a1.axhline(sy, color=CORNER, lw=3, zorder=0)
a1.scatter(H[sel, 0], H[sel, 1], marker="s", s=22, color=BASIN, alpha=0.55, lw=0, zorder=1)
rmin, rmax = 50, 250
a1.add_patch(Circle(c0, rmax, facecolor=DOGWOOD, alpha=0.35, edgecolor=PINE, lw=1.5, zorder=2))
a1.add_patch(Circle(c0, rmin, facecolor="white", edgecolor=PINE, lw=1.5, zorder=3))
ang = 0.9
mp0 = c0 + 170 * np.array([np.cos(ang), np.sin(ang)])
a1.annotate("", xy=mp0, xytext=c0, arrowprops=dict(arrowstyle="->", color=NAVY, lw=1.4), zorder=5)
a1.scatter(*c0, s=110, color=CLAY, edgecolor="white", lw=1.2, zorder=6)
a1.scatter(*mp0, s=110, marker="D", color=NAVY, edgecolor="white", lw=1.2, zorder=6)
k = int(((np.hypot(*(H - c0).T) <= rmax)).sum())
a1.text(c0[0] - rmin * 0.15, c0[1] - rmin - 18, "50 m", ha="center", va="top", fontsize=9, color=PINE, zorder=7,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
a1.text(c0[0], c0[1] - rmax - 12, "250 m", ha="center", va="top", fontsize=9, color=PINE, zorder=7,
        bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none"))
a1.set_xlim(c0[0] - win, c0[0] + win); a1.set_ylim(c0[1] - win, c0[1] + win); a1.set_aspect("equal"); a1.axis("off")
a1.set_title(f"Donut mask: {k} addresses within 250 m", fontsize=11, color=NAVY)
a1.legend(handles=[Line2D([], [], marker="o", ls="", color=CLAY, markersize=9, label="True location"),
                   Line2D([], [], marker="D", ls="", color=NAVY, markersize=8, label="Masked location"),
                   Line2D([], [], marker="s", ls="", color=BASIN, alpha=0.55, markersize=6, label="Other addresses"),
                   Patch(facecolor=DOGWOOD, alpha=0.6, edgecolor=PINE, label="Area the mask can land in")],
          loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=9)
a2.plot(maxes, reid_rand, "-o", color=CLAY, lw=2, label="Random displacement (0 to the maximum)")
a2.plot(maxes, reid_donut, "-o", color=PINE, lw=2, label="Donut (a fifth of the maximum to the maximum)")
a2.set_xlabel("Maximum displacement (m)"); a2.set_ylabel("Cases whose nearest address is the true one (%)")
a2.set_ylim(0, 100); a2.grid(color=FOG); a2.legend(frameon=False, fontsize=9, loc="upper right")
for m, kk in zip(maxes, kmed):
    if m in (50, 100, 200):
        y = reid_rand[maxes.index(m)]
        a2.annotate(f"about {kk} addresses\nwithin {m} m", (m, y), xytext=(m + 10, y + 14), fontsize=8.5, color=BASIN,
                    arrowprops=dict(arrowstyle="-", color=BASIN, lw=0.6))
for s in ("top", "right"):
    a2.spines[s].set_visible(False)
fig.subplots_adjust(left=0.01, right=0.98, top=0.92, bottom=0.22, wspace=0.18)
save(fig, f"{OUT}/geomasking.png")

# 2. Object detection accuracy: IoU, true and false positives
truth = [(0, 0, 12, 9), (18, 1, 10, 8), (34, 0, 14, 11), (52, 2, 9, 9), (0, 18, 11, 10), (17, 17, 13, 10),
         (36, 19, 10, 12), (52, 18, 12, 9), (1, 35, 12, 8), (19, 34, 9, 11), (34, 35, 15, 9), (53, 34, 10, 10)]
offsets = {0: (1, 1, 0, 0), 1: (2, -1, -1, 1), 2: (0, 0, -2, 0), 4: (1, -1, 0, 1), 5: (5, 3, -3, -2),
           6: (0, 1, 0, -1), 7: (-1, 0, 1, 0), 9: (3, 3, 0, 0), 10: (1, 0, -1, 1)}
dets = []
for i, (dx, dy, dw, dh) in offsets.items():
    x, y, w, h = truth[i]
    dets.append((x + dx, y + dy, w + dw, h + dh))
dets += [(26, 12, 5, 3), (62, 46, 4, 3)]     # a shed and a parked trailer

def iou(a, b):
    ax0, ay0, aw, ah = a; bx0, by0, bw, bh = b
    ix = max(0, min(ax0 + aw, bx0 + bw) - max(ax0, bx0)); iy = max(0, min(ay0 + ah, by0 + bh) - max(ay0, by0))
    inter = ix * iy
    return inter / (aw * ah + bw * bh - inter)

matched_t, tp, fp = set(), [], []
for j, d in enumerate(dets):
    best = max(range(len(truth)), key=lambda i: iou(d, truth[i]))
    if iou(d, truth[best]) >= 0.5 and best not in matched_t:
        matched_t.add(best); tp.append(j)
    else:
        fp.append(j)
fn = [i for i in range(len(truth)) if i not in matched_t]
P = len(tp) / len(dets); R = len(tp) / len(truth); F1 = 2 * P * R / (P + R)
print("TP", len(tp), "FP", len(fp), "FN", len(fn), "P", round(P, 2), "R", round(R, 2), "F1", round(F1, 2))
print("IoUs", [round(max(iou(d, t) for t in truth), 2) for d in dets])

fig, (b1, b2) = plt.subplots(1, 2, figsize=(12, 5.0), gridspec_kw=dict(width_ratios=[1, 1.5]))
A = (0, 0, 10, 8); B = (3, 2, 10, 8)
b1.add_patch(Rectangle(A[:2], A[2], A[3], facecolor=FOG, edgecolor=BASIN, lw=2))
b1.add_patch(Rectangle(B[:2], B[2], B[3], facecolor="none", edgecolor=BLUE, lw=2.5, ls="--"))
ix0, iy0 = 3, 2; b1.add_patch(Rectangle((ix0, iy0), 7, 6, facecolor=DOGWOOD, edgecolor="none", alpha=0.9))
v = iou(A, B)
b1.text(6.5, 5, f"Overlap\n{7*6} m²", ha="center", va="center", fontsize=9.5, color=NAVY)
b1.text(6.5, -1.6, f"IoU = overlap ÷ union = 42 ÷ {80 + 80 - 42} = {v:.2f}", ha="center", fontsize=10, color=NAVY)
b1.set_xlim(-1, 14); b1.set_ylim(-3, 11); b1.set_aspect("equal"); b1.axis("off")
b1.set_title("Intersection over union", fontsize=11, color=NAVY)
for i, t in enumerate(truth):
    b2.add_patch(Rectangle(t[:2], t[2], t[3], facecolor=CLAY if i in fn else FOG, alpha=0.35 if i in fn else 1,
                           edgecolor=BASIN, lw=1.4))
for j, d in enumerate(dets):
    b2.add_patch(Rectangle(d[:2], d[2], d[3], facecolor="none", edgecolor=PINE if j in tp else POPLAR, lw=2.2, ls="--"))
b2.set_xlim(-2, 68); b2.set_ylim(-2, 50); b2.set_aspect("equal"); b2.axis("off")
b2.set_title(f"Precision {P:.2f}, recall {R:.2f}, F1 {F1:.2f}", fontsize=11, color=NAVY)
b2.legend(handles=[Patch(facecolor=FOG, edgecolor=BASIN, label="Reference footprint"),
                   Patch(facecolor="none", edgecolor=PINE, ls="--", lw=2, label=f"True positive, IoU 0.5 or more ({len(tp)})"),
                   Patch(facecolor="none", edgecolor=POPLAR, ls="--", lw=2, label=f"False positive ({len(fp)})"),
                   Patch(facecolor=CLAY, alpha=0.35, edgecolor=BASIN, label=f"Missed, a false negative ({len(fn)})")],
          loc="upper center", bbox_to_anchor=(0.5, 0.0), ncol=2, frameon=False, fontsize=9)
fig.subplots_adjust(left=0.01, right=0.99, top=0.92, bottom=0.17, wspace=0.08)
save(fig, f"{OUT}/detection-accuracy.png")
