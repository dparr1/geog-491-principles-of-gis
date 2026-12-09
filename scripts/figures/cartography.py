"""Diagrams for Chapter 18, Cartography and Geovisualization (images/cartography/).

Run from the repository root:  python3 scripts/figures/cartography.py
Needs matplotlib, numpy, and shapely. The state, its 100 counties, and every value
are made up (seed 18). Class breaks are computed here, including natural breaks
with the Fisher-Jenks algorithm written below; the color-vision simulation uses the
Machado, Oliveira, and Fernandes (2009) matrices for full deuteranopia.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon, Patch, Rectangle
from matplotlib.lines import Line2D
import shapely
from shapely.geometry import Polygon, MultiPoint, Point

OUT = "images/cartography"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(18)

# ---------------------------------------------------------------- made-up state and counties
STATE = Polygon([(0, 0.9), (1.2, 1.5), (2.6, 1.2), (4.2, 1.1), (5.6, 0.8), (6.8, 0.2), (8.2, 0.6),
                 (9.0, 1.3), (9.7, 2.2), (10.2, 3.0), (9.6, 3.6), (6.0, 3.6), (2.5, 3.6), (1.3, 3.0), (0.4, 1.9)])
seeds = []
minx, miny, maxx, maxy = STATE.bounds
while len(seeds) < 100:                       # spread seeds out a little (simple dart throwing)
    p = (rng.uniform(minx, maxx), rng.uniform(miny, maxy))
    if STATE.contains(Point(p)) and all(np.hypot(p[0] - q[0], p[1] - q[1]) > 0.42 for q in seeds):
        seeds.append(p)
seeds = np.array(seeds)
cells = shapely.voronoi_polygons(MultiPoint(seeds), extend_to=STATE.buffer(1), ordered=True)
counties = [g.intersection(STATE) for g in cells.geoms]
assert len(counties) == 100
area = np.array([c.area for c in counties])
cx, cy = seeds[:, 0], seeds[:, 1]

# households: a few urban counties, many small rural ones
cities = rng.choice(np.where((cx > 1.5) & (cx < 8.5))[0], 8, replace=False)
hh = np.clip(rng.lognormal(np.log(14000), 0.5, 100), 2500, 40000)
hh[cities] = rng.uniform(90000, 420000, 8)
# share of households with no broadband: higher in the east and far west, lower in cities
rate = 13 + 6 * np.clip((cx - 6) / 4, 0, 1) + 5 * np.clip((2 - cx) / 2, 0, 1) + rng.normal(0, 2.4, 100)
rate[cities] -= rng.uniform(4, 7, 8)
out = rng.choice(np.setdiff1d(np.arange(100), cities), 7, replace=False)
rate[out] += rng.uniform(7, 13, 7)
rate = np.clip(rate, 5, 38)
nobb = hh * rate / 100
moe_pts = 1.645 * rng.uniform(3.2, 5.2, 100) * np.sqrt(nobb) / hh * 100   # 90% MOE, percentage points


def jenks(values, k):
    """Fisher-Jenks natural breaks: the k classes of sorted values that minimize the
    sum of squared deviations from the class means. Returns each class's upper bound."""
    x = np.sort(np.asarray(values, float)); n = len(x)
    cs, cs2 = np.concatenate([[0], np.cumsum(x)]), np.concatenate([[0], np.cumsum(x * x)])
    def ssd(i, j):
        s, m = cs[j] - cs[i], j - i
        return cs2[j] - cs2[i] - s * s / m
    cost = np.full((k + 1, n + 1), np.inf); back = np.zeros((k + 1, n + 1), int); cost[0, 0] = 0
    for c in range(1, k + 1):
        for j in range(c, n + 1):
            cand = [cost[c - 1, i] + ssd(i, j) for i in range(c - 1, j)]
            back[c, j] = int(np.argmin(cand)) + c - 1; cost[c, j] = min(cand)
    ends, j = [], n
    for c in range(k, 0, -1):
        ends.append(x[j - 1]); j = back[c, j]
    return np.array(ends[::-1])


def equal_interval(v, k):
    return v.min() + (v.max() - v.min()) * np.arange(1, k + 1) / k


def quantile(v, k):
    x = np.sort(v); n = len(x)
    return np.array([x[int(np.ceil(n * c / k)) - 1] for c in range(1, k + 1)])


def classify(v, br):
    return np.minimum(np.searchsorted(br, v - 1e-9), len(br) - 1)


def gvf(v, cls):
    within = sum(((v[cls == c] - v[cls == c].mean()) ** 2).sum() for c in np.unique(cls))
    return 1 - within / ((v - v.mean()) ** 2).sum()


YLGNBU = ["#ffffcc", "#a1dab4", "#41b6c4", "#2c7fb8", "#253494"]
ORRD = ["#fef0d9", "#fdcc8a", "#fc8d59", "#e34a33", "#b30000"]


def draw(ax, colors, hatch_mask=None, edge="white", lw=0.5):
    for i, c in enumerate(counties):
        for g in getattr(c, "geoms", [c]):
            ax.add_patch(MplPolygon(np.array(g.exterior.coords), closed=True, facecolor=colors[i],
                                    edgecolor=edge, lw=lw, zorder=1))
            if hatch_mask is not None and hatch_mask[i]:
                ax.add_patch(MplPolygon(np.array(g.exterior.coords), closed=True, facecolor="none",
                                        edgecolor=NAVY, hatch="////", lw=0, zorder=2))
    ax.add_patch(MplPolygon(np.array(STATE.exterior.coords), closed=True, fill=False, edgecolor=NAVY, lw=1, zorder=3))
    ax.set_xlim(-0.2, 10.4); ax.set_ylim(0.0, 3.8); ax.set_aspect("equal"); ax.axis("off")


def legend_labels(br, cls, lo, dec=1):
    counts = np.bincount(cls, minlength=len(br))
    edges = np.concatenate([[lo], br])
    return [f"{edges[i]:.{dec}f} to {edges[i + 1]:.{dec}f} ({counts[i]})" for i in range(len(br))]


# ---------------------------------------------------------------- 1. three classifications
methods = [("Equal interval", equal_interval(rate, 5)), ("Quantile", quantile(rate, 5)),
           ("Natural breaks (Jenks)", jenks(rate, 5))]
fig, axes = plt.subplots(2, 3, figsize=(13.5, 7.2), gridspec_kw=dict(height_ratios=[2.1, 1], hspace=0.28))
for col, (name, br) in enumerate(methods):
    cls = classify(rate, br)
    top = np.bincount(cls, minlength=5)[3:].sum()
    print(f"{name}: breaks {np.round(br, 1)}, counts {np.bincount(cls, minlength=5)}, "
          f"top two classes {top}, GVF {gvf(rate, cls):.3f}")
    ax = axes[0, col]
    draw(ax, [YLGNBU[c] for c in cls])
    ax.set_title(name)
    ax.legend(handles=[Patch(facecolor=YLGNBU[i], edgecolor=BASIN, lw=0.4, label=l)
                       for i, l in enumerate(legend_labels(br, cls, rate.min()))],
              loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=2, fontsize=8.5, frameon=False,
              title="Percent of households (number of counties)", title_fontsize=9)
    hx = axes[1, col]
    edges = np.concatenate([[rate.min()], br])
    for i in range(5):
        hx.axvspan(edges[i], edges[i + 1], color=YLGNBU[i], alpha=0.45, lw=0)
    hx.hist(rate, bins=np.arange(4, 40, 1), color=NAVY, alpha=0.75, edgecolor="white", lw=0.4)
    for b in br[:-1]:
        hx.axvline(b, color=CLAY, lw=1.6)
    hx.set_xlim(rate.min() - 0.5, rate.max() + 0.5)
    hx.set_xlabel("Households with no broadband (%)", fontsize=9.5)
    hx.set_ylabel("Counties" if col == 0 else "", fontsize=9.5)
    for s in ("top", "right"):
        hx.spines[s].set_visible(False)
save(fig, f"{OUT}/classification.png")

# ---------------------------------------------------------------- 2. counts, rates, and symbols
cnt_br = jenks(nobb, 5); cnt_cls = classify(nobb, cnt_br)
rt_br = jenks(rate, 5); rt_cls = classify(rate, rt_br)
big = np.argsort(-nobb)[:5]
print("five largest counts:", np.round(nobb[big]).astype(int), "their rates", np.round(rate[big], 1),
      "ranks by rate", [int((rate > rate[i]).sum()) + 1 for i in big])
print("state rate", round(nobb.sum() / hh.sum() * 100, 1), "mean county rate", round(rate.mean(), 1),
      "highest-rate county", round(rate.max(), 1))
print("area share of top two rate classes", round(area[rt_cls >= 3].sum() / area.sum() * 100),
      "% ; household share", round(hh[rt_cls >= 3].sum() / hh.sum() * 100), "%")
fig, axes = plt.subplots(1, 3, figsize=(14.5, 3.9))
draw(axes[0], [ORRD[c] for c in cnt_cls])
axes[0].set_title("Count, as a choropleth (misleading)")
axes[0].legend(handles=[Patch(facecolor=ORRD[i], edgecolor=BASIN, lw=0.4, label=l) for i, l in
                        enumerate(legend_labels(cnt_br / 1000, cnt_cls, nobb.min() / 1000))],
               loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=2, fontsize=8, frameon=False,
               title="Thousands of households (counties)", title_fontsize=8.5)
draw(axes[1], [ORRD[c] for c in rt_cls])
axes[1].set_title("Rate, as a choropleth")
axes[1].legend(handles=[Patch(facecolor=ORRD[i], edgecolor=BASIN, lw=0.4, label=l) for i, l in
                        enumerate(legend_labels(rt_br, rt_cls, rate.min()))],
               loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=2, fontsize=8, frameon=False,
               title="Percent of households (counties)", title_fontsize=8.5)
draw(axes[2], [FOG] * 100, edge=CORNER)
smax = 520                                   # area of the largest circle, in points squared
sizes = smax * nobb / nobb.max()             # circle AREA proportional to the count
o = np.argsort(-sizes)
axes[2].scatter(cx[o], cy[o], s=sizes[o], color=CLAY, alpha=0.75, edgecolor="white", lw=0.6, zorder=4)
axes[2].set_title("Count, as proportional symbols")
leg_vals = [2000, 10000, 30000]
axes[2].legend(handles=[Line2D([], [], marker="o", ls="", color=CLAY, alpha=0.75, markeredgecolor="white",
                               markersize=np.sqrt(smax * v / nobb.max()), label=f"{v:,}") for v in leg_vals],
               loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, fontsize=8, frameon=False,
               title="Households with no broadband", title_fontsize=8.5, columnspacing=2.5)
save(fig, f"{OUT}/normalization.png")

# ---------------------------------------------------------------- 3. uncertainty
lo, hi = rate - moe_pts, rate + moe_pts
cv = moe_pts / 1.645 / rate * 100
br3 = jenks(rate, 5 - 2); cls3 = classify(rate, br3)
cross5 = np.array([any(lo[i] < b < hi[i] for b in rt_br[:-1]) for i in range(100)])
cross3 = np.array([any(lo[i] < b < hi[i] for b in br3[:-1]) for i in range(100)])
print("CV range", round(cv.min(), 1), "to", round(cv.max(), 1), "; median MOE", round(np.median(moe_pts), 1), "points")
print("90% interval crosses a break: 5 classes", int(cross5.sum()), "; 3 classes", int(cross3.sum()), "breaks", np.round(br3, 1))
top15 = np.argsort(-rate)[:15]
print("top 15 rates", np.round(rate[top15], 1), "moe", np.round(moe_pts[top15], 1))
r1, r5 = top15[0], top15[4]
print("rank 1 minus rank 5:", round(rate[r1] - rate[r5], 1), "MOE of difference", round(np.hypot(moe_pts[r1], moe_pts[r5]), 1))
c3 = [ORRD[0], ORRD[2], ORRD[4]]
fig = plt.figure(figsize=(15, 4.9))
ax = fig.add_axes([0.06, 0.12, 0.25, 0.78])
xmax = rate.max() + moe_pts[top15].max() + 0.5
edges = np.concatenate([[rate.min()], rt_br[:-1], [xmax]])
for i in range(5):
    ax.axvspan(edges[i], edges[i + 1], color=ORRD[i], alpha=0.45, lw=0)
for b in rt_br[:-1]:
    ax.axvline(b, color=BASIN, lw=0.8, ls=":")
ypos = np.arange(15)[::-1]
for y, i in zip(ypos, top15):
    ax.plot([lo[i], hi[i]], [y, y], color=NAVY, lw=2, solid_capstyle="butt")
    ax.scatter(rate[i], y, s=40, color=NAVY, zorder=3, edgecolor="white", lw=0.8)
ax.set_yticks(ypos); ax.set_yticklabels([f"Rank {k + 1}" for k in range(15)], fontsize=8.5)
ax.set_xlim(rate[top15].min() - moe_pts[top15].max() - 0.5, xmax)
ax.set_xlabel("No broadband (%), with 90% margin of error", fontsize=9.5)
ax.set_title("The 15 highest estimates", loc="left")
for s_ in ("top", "right"):
    ax.spines[s_].set_visible(False)
for k, (cls_, br_, cols, cr, ttl) in enumerate([(rt_cls, rt_br, ORRD, cross5, "Five classes"),
                                                 (cls3, br3, c3, cross3, "Three classes")]):
    a = fig.add_axes([0.335 + k * 0.335, 0.30, 0.32, 0.60])
    draw(a, [cols[c] for c in cls_], hatch_mask=cr)
    a.set_title(f"{ttl}: {int(cr.sum())} of 100 hatched")
    a.legend(handles=[Patch(facecolor=cols[i], edgecolor=BASIN, lw=0.4, label=l) for i, l in
                      enumerate(legend_labels(br_, cls_, rate.min()))] +
             [Patch(facecolor="white", edgecolor=NAVY, hatch="////", lw=0.4, label="Interval spans a break")],
             loc="upper center", bbox_to_anchor=(0.5, 0.06), ncol=2, fontsize=8, frameon=False,
             title="Percent of households (counties)", title_fontsize=8.5)
save(fig, f"{OUT}/uncertainty.png")

# ---------------------------------------------------------------- 4. color schemes and color vision
def hex2rgb(h):
    return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)]) / 255


def to_lin(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - 0.055)


DEUT = np.array([[0.367322, 0.860646, -0.227968],
                 [0.280085, 0.672501, 0.047413],
                 [-0.011820, 0.042940, 0.968881]])


def deuteranopia(h):
    return to_srgb(DEUT @ to_lin(hex2rgb(h)))


def gray(h):
    y = to_lin(hex2rgb(h)) @ np.array([0.2126, 0.7152, 0.0722])   # relative luminance
    v = to_srgb(np.array([y]))[0]
    return np.array([v, v, v])


schemes = [("Rainbow", ["#d7191c", "#ff8c00", "#ffff33", "#33a02c", "#1f78b4"]),
           ("Sequential (YlGnBu)", YLGNBU),
           ("Diverging, red-green (RdYlGn)", ["#d7191c", "#fdae61", "#ffffbf", "#a6d96a", "#1a9641"]),
           ("Diverging (PuOr)", ["#e66101", "#fdb863", "#f7f7f7", "#b2abd2", "#5e3c99"])]
views = [("Typical color vision", hex2rgb), ("Simulated deuteranopia", deuteranopia), ("Lightness only", gray)]
fig, ax = plt.subplots(figsize=(11.5, 4.6))
for r, (sname, cols) in enumerate(schemes):
    y = len(schemes) - 1 - r
    ax.text(-0.3, y + 0.4, sname, ha="right", va="center", fontsize=10.5)
    for v, (vname, fn) in enumerate(views):
        x0 = v * 6.2
        for k, h in enumerate(cols):
            ax.add_patch(Rectangle((x0 + k, y), 1, 0.8, facecolor=fn(h), edgecolor="white", lw=1.5))
for v, (vname, _) in enumerate(views):
    ax.text(v * 6.2 + 2.5, len(schemes) + 0.05, vname, ha="center", va="bottom", fontsize=11, fontweight="bold")
ax.set_xlim(-0.2, 18.4); ax.set_ylim(-0.2, len(schemes) + 0.5); ax.axis("off")
save(fig, f"{OUT}/color-schemes.png")
