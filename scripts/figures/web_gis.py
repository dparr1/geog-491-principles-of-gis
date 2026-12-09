"""Diagrams for Chapter 19, Web GIS, Cloud, and Emerging Technologies (images/web-gis/).

Run from the repository root:  python3 scripts/figures/web_gis.py
Needs matplotlib and numpy. Figure 1 is a diagram. In figure 2, tile numbers
for Chapel Hill are computed with the standard Web Mercator tiling formulas.
In figure 3, the buildings, detections, and confidence scores are synthetic;
IoU, precision, recall, and F1 are computed here.
"""
import os, sys, math
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, Patch

OUT = "images/web-gis"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(19)

# ---------------------------------------------------------------------------
# 1. Web GIS architecture: where the data live, the servers, and the clients
fig, ax = plt.subplots(figsize=(13, 6.8))
ax.set_xlim(0, 13); ax.set_ylim(-0.55, 6.8); ax.axis("off")

def box(x, y, w, h, title, sub, face):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                facecolor=face, edgecolor=NAVY, lw=1.3))
    ax.text(x + w / 2, y + h - 0.2, title, ha="center", va="top", fontsize=10.5, weight="bold", color=NAVY)
    ax.text(x + w / 2, y + h - 0.55, sub, ha="center", va="top", fontsize=8.8, color=NAVY, linespacing=1.3)

def arrow(x0, y0, x1, y1, color=NAVY, two=False):
    ax.annotate("", xy=(x1, y1), xytext=(x0, y0),
                arrowprops=dict(arrowstyle="<|-|>" if two else "-|>", color=color, lw=1.4,
                                shrinkA=2, shrinkB=2, mutation_scale=12))

def label(x, y, s, color):
    ax.text(x, y, s, ha="center", va="center", fontsize=8.5, color=color, style="italic",
            bbox=dict(facecolor="white", edgecolor="none", pad=1.0))

for x, w, t in [(0.1, 3.0, "Where the data live"), (4.2, 3.9, "Servers: ArcGIS Online or Enterprise"),
                (9.2, 3.7, "Clients")]:
    ax.text(x + w / 2, 6.7, t, ha="center", va="top", fontsize=12.5, weight="bold", color=NAVY)

box(0.1, 4.75, 3.0, 1.4, "ArcGIS Pro project", "file geodatabase,\nyour analysis results", FOG)
box(0.1, 2.85, 3.0, 1.4, "Enterprise geodatabase", "a city's or university's\ndatabase server", FOG)
box(0.1, 0.45, 3.0, 1.85, "Cloud storage", "imagery as Cloud Optimized\nGeoTIFFs, searchable\nthrough a STAC catalog", FOG)

box(4.2, 5.0, 3.9, 1.15, "Hosted feature layer", "a copy of the features: query, filter, edit", WATER)
box(4.2, 3.6, 3.9, 1.15, "Hosted tile or vector tile layer", "a copy, drawn ahead as tiles: fast", WATER)
box(4.2, 2.2, 3.9, 1.15, "Referenced map or feature layer", "Enterprise: data stay in the database", DOGWOOD)
box(4.2, 0.45, 3.9, 1.5, "Imagery layer (image service)", "reads imagery where it lives and\nprocesses pixels on request (NDVI)", DOGWOOD)

box(9.2, 4.45, 3.7, 1.7, "Web map (Map Viewer)", "layers, symbols, and pop-ups,\nsaved as an item", SAND)
box(9.2, 2.2, 3.7, 1.8, "Apps built on web maps", "Dashboards, StoryMaps,\nInstant Apps, Experience Builder", SAND)
box(9.2, 0.45, 3.7, 1.4, "Other clients", "ArcGIS Pro, Field Maps,\nJavaScript apps, Python", SAND)

arrow(3.1, 5.5, 4.2, 5.55, PINE); arrow(3.1, 5.2, 4.2, 4.2, PINE)
label(3.65, 4.75, "share:\ncopy", PINE)
arrow(3.1, 3.4, 4.2, 2.8, BERRY); label(3.65, 3.05, "register:\nreference", BERRY)
arrow(3.1, 1.3, 4.2, 1.2, BERRY); label(3.65, 1.7, "read only\nwhat is needed", BERRY)
arrow(8.1, 5.55, 9.2, 5.3, two=True)
arrow(8.1, 4.2, 9.2, 4.9, two=True)
arrow(8.1, 2.8, 9.2, 4.6, two=True)
arrow(8.1, 1.2, 9.2, 1.15, two=True)
arrow(11.05, 4.45, 11.05, 4.0)
ax.text(12.9, -0.5, "Clients send requests: a tile (zoom/x/y), or a query with a where clause and extent.\n"
        "Servers answer with PNG or JPEG tiles, vector tiles, or features as JSON.", ha="right", va="bottom",
        fontsize=8.8, color=NAVY, style="italic", linespacing=1.4)
ax.legend(handles=[Patch(facecolor=WATER, edgecolor=NAVY, label="Hosted: stored in ArcGIS Online, counts against storage"),
                   Patch(facecolor=DOGWOOD, edgecolor=NAVY, label="Referenced: the data stay where they are")],
          loc="lower left", bbox_to_anchor=(0.0, -0.06), ncol=1, frameon=False, fontsize=9)
save(fig, f"{OUT}/architecture.png")

# ---------------------------------------------------------------------------
# 2. The tile pyramid, and raster versus vector tiles
lat, lon = 35.9132, -79.0558   # Chapel Hill

def tile_xy(lat, lon, z):
    n = 2 ** z
    x = (lon + 180) / 360 * n
    y = (1 - math.log(math.tan(math.radians(lat)) + 1 / math.cos(math.radians(lat))) / math.pi) / 2 * n
    return x, y

fig = plt.figure(figsize=(13, 4.9))
gs = fig.add_gridspec(1, 6, width_ratios=[1, 1, 1, 1, 0.12, 2.3], wspace=0.25)
for z in range(4):
    ax = fig.add_subplot(gs[0, z])
    n = 2 ** z
    fx, fy = tile_xy(lat, lon, z)
    tx, ty = int(fx), int(fy)
    for i in range(n):
        for j in range(n):
            hit = (i == tx and j == ty)
            ax.add_patch(Rectangle((i, j), 1, 1, facecolor=POPLAR if hit else WATER, edgecolor=NAVY, lw=0.8))
    ax.plot(fx, fy, "o", color=CLAY, ms=5, mec="white", mew=0.8)
    ax.set_xlim(0, n); ax.set_ylim(n, 0); ax.set_aspect("equal"); ax.axis("off")
    ax.set_title(f"Zoom {z}: {n * n} tile{'s' if n > 1 else ''}", fontsize=10.5)
    ax.text(n / 2, n * 1.08, f"Chapel Hill: {z}/{tx}/{ty}", ha="center", va="top", fontsize=9, color=NAVY)
    print("zoom", z, "tile", tx, ty)
for z in [8, 12, 16]:
    fx, fy = tile_xy(lat, lon, z)
    print("zoom", z, "tile", int(fx), int(fy))

ax = fig.add_subplot(gs[0, 5])
t = np.linspace(0, 1, 600)
rx, ry = 0.08 + 0.84 * t, 0.52 + 0.26 * np.sin(2.4 * np.pi * t)
N = 16
img = np.ones((N, N, 3))
for xx, yy in zip(rx, ry):
    img[min(N - 1, int(yy * N)), min(N - 1, int(xx * N))] = [0.91, 0.33, 0.31]
ax.imshow(img, extent=(0, 1, 0, 1), origin="lower", interpolation="nearest")
ax.plot(rx + 1.12, ry, color=CLAY, lw=3, solid_capstyle="round")
ax.add_patch(Rectangle((0, 0), 1, 1, fill=False, edgecolor=NAVY, lw=1))
ax.add_patch(Rectangle((1.12, 0), 1, 1, fill=False, edgecolor=NAVY, lw=1))
ax.text(0.5, 1.05, "Raster tile:\npixels, styled on the server", ha="center", va="bottom", fontsize=9.5)
ax.text(1.62, 1.05, "Vector tile:\ngeometry, styled in the browser", ha="center", va="bottom", fontsize=9.5)
ax.set_xlim(-0.03, 2.15); ax.set_ylim(-0.05, 1.32); ax.set_aspect("equal"); ax.axis("off")
ax.set_title("A road, zoomed in past its tile's level", fontsize=10.5, pad=2)
fig.subplots_adjust(left=0.01, right=0.99, top=0.88, bottom=0.08)
save(fig, f"{OUT}/tiles.png")

for z in [0, 4, 8, 12, 16, 19]:
    mpp = 2 * math.pi * 6378137 / 256 / 2 ** z
    print(f"zoom {z}: tiles {4 ** z:,}  m/px equator {mpp:,.2f}  at Chapel Hill {mpp * math.cos(math.radians(lat)):,.2f}")

# ---------------------------------------------------------------------------
# 3. Measuring a model: IoU, and precision and recall as the confidence threshold changes
def iou(a, b):
    ax0, ay0, ax1, ay1 = a; bx0, by0, bx1, by1 = b
    ix = max(0, min(ax1, bx1) - max(ax0, bx0)); iy = max(0, min(ay1, by1) - max(ay0, by0))
    inter = ix * iy
    union = (ax1 - ax0) * (ay1 - ay0) + (bx1 - bx0) * (by1 - by0) - inter
    return inter, union, inter / union

ref = (0, 0, 12, 9); det = (2, 1.5, 14, 10.5)
inter, union, v = iou(ref, det)
print("IoU example", inter, union, round(v, 2))

nref = 300
kind = rng.choice(["open", "trees", "mobile"], nref, p=[0.72, 0.18, 0.10])
p_det = np.where(kind == "open", 0.95, np.where(kind == "trees", 0.55, 0.6))
found = rng.random(nref) < p_det
conf = np.where(kind == "open", rng.beta(9, 1.6, nref), rng.beta(3.2, 2.2, nref))
conf_all = np.where(found, conf, -1.0)
n_fp = 70
conf_fp = rng.beta(2.0, 3.0, n_fp)
ths = np.round(np.arange(0.05, 0.96, 0.05), 2)
P, R, F = [], [], []
for th in ths:
    tp = (conf_all >= th).sum(); fp = (conf_fp >= th).sum()
    p = tp / (tp + fp) if tp + fp else 1.0; r = tp / nref
    P.append(p); R.append(r); F.append(2 * p * r / (p + r) if p + r else 0)
P, R, F = map(np.array, (P, R, F))
best = ths[F.argmax()]
for th in [0.1, 0.5, 0.9]:
    k = int(np.argmin(abs(ths - th)))
    print(f"threshold {th}: precision {P[k]:.2f} recall {R[k]:.2f} F1 {F[k]:.2f}")
print("best F1 threshold", best, round(F.max(), 2))
for kd in ["open", "trees", "mobile"]:
    m = kind == kd
    print(kd, m.sum(), "recall at 0.5:", round(((conf_all >= 0.5) & m).sum() / m.sum(), 2))

fig, (a1, a2) = plt.subplots(1, 2, figsize=(12.5, 5), gridspec_kw=dict(width_ratios=[1, 1.35]))
w = ref[2] - ref[0]; h = ref[3] - ref[1]
a1.add_patch(Rectangle(ref[:2], w, h, facecolor=CORNER, edgecolor=BASIN, lw=1.5))
a1.add_patch(Rectangle((det[0], det[1]), ref[2] - det[0], ref[3] - det[1], facecolor=DOGWOOD, edgecolor="none"))
a1.add_patch(Rectangle(det[:2], det[2] - det[0], det[3] - det[1], facecolor="none", edgecolor=BLUE, lw=2, ls="--"))
a1.text(0.4, 0.4, f"Reference\n{w * h:.0f} m²", fontsize=9.5, color=BASIN, va="bottom")
a1.text(13.7, 10.2, f"Detection\n{(det[2] - det[0]) * (det[3] - det[1]):.0f} m²", fontsize=9.5, color=BLUE,
        ha="right", va="top")
a1.text(7.0, 5.25, f"Overlap\n{inter:.0f} m²", fontsize=10, ha="center", va="center", color=PINE, weight="bold")
a1.text(7.0, -1.1, f"IoU = overlap ÷ union = {inter:.0f} ÷ {union:.0f} = {v:.2f}", ha="center", fontsize=10.5)
a1.text(7.0, -2.1, "a match at a threshold of 0.5, but not at 0.75", ha="center", fontsize=9.5, color=BASIN)
a1.set_xlim(-0.5, 14.5); a1.set_ylim(-2.6, 11.5); a1.set_aspect("equal"); a1.axis("off")
a1.set_title("Do two footprints match?", fontsize=12)
a2.plot(ths, P, color=PINE, lw=2.2, label="Precision")
a2.plot(ths, R, color=POPLAR, lw=2.2, label="Recall")
a2.plot(ths, F, color=NAVY, lw=2.2, ls="--", label="F1 score")
a2.axvline(best, color=BASIN, lw=1, ls=":")
a2.text(best + 0.01, 0.08, f"best F1\nat {best:.2f}", fontsize=9, color=BASIN)
a2.set_xlabel("Lowest confidence score kept"); a2.set_ylabel("Score")
a2.set_ylim(0, 1.02); a2.set_xlim(0.05, 0.95)
a2.grid(color=FOG); a2.spines[["top", "right"]].set_visible(False)
a2.legend(frameon=False, loc="lower left", bbox_to_anchor=(0.0, 0.18))
a2.set_title("Keeping only confident detections", fontsize=12)
fig.subplots_adjust(left=0.02, right=0.98, top=0.9, bottom=0.12, wspace=0.18)
save(fig, f"{OUT}/geoai-accuracy.png")
