"""Diagrams for Chapter 10, 3D Modeling and Visualization (images/modeling-3d/).

Run from the repository root:  python3 scripts/figures/modeling_3d.py
Needs matplotlib and numpy. Buildings, terrain, and lidar returns are
synthetic (fixed seed). Sun positions and shadow lengths are computed from
standard solar geometry for the latitude of Chapel Hill.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon as MplPolygon
from matplotlib.lines import Line2D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection

OUT = "images/modeling-3d"
os.makedirs(OUT, exist_ok=True)
rng = np.random.default_rng(10)


def box_faces(x0, y0, z0, dx, dy, dz):
    """The six faces of a box, as lists of (x, y, z) corners."""
    x1, y1, z1 = x0 + dx, y0 + dy, z0 + dz
    return [
        [(x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0)],
        [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)],
        [(x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)],
        [(x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)],
        [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)],
    ]


def clean3d(ax, title):
    ax.set_title(title, pad=0)
    ax.set_axis_off()
    ax.set_box_aspect((1, 1, 0.75))


# 1. 2.5D surface, true 3D multipatch, and voxels --------------------------------
fig = plt.figure(figsize=(12, 4.3))

ax = fig.add_subplot(1, 3, 1, projection="3d")
ax.computed_zorder = False
g = np.linspace(0, 10, 41)
X, Y = np.meshgrid(g, g)
Z = 1.2 + 0.9 * np.sin(X / 2.2) * np.cos(Y / 3.0) + 0.08 * X
ax.plot_surface(X, Y, Z, color=LAND, edgecolor=PINE, lw=0.15, alpha=0.95)
px, py = 6.0, 4.0
pz = 1.2 + 0.9 * np.sin(px / 2.2) * np.cos(py / 3.0) + 0.08 * px
ax.plot([px, px], [py, py], [pz, 5], color=CLAY, lw=1.8, ls="--", zorder=10)
ax.scatter([px], [py], [pz], color=CLAY, s=45, depthshade=False, zorder=11)
ax.set_zlim(0, 6)
clean3d(ax, "2.5D surface")
ax.text2D(0.5, -0.02, "One z for each x, y", transform=ax.transAxes, ha="center", fontsize=10)

ax = fig.add_subplot(1, 3, 2, projection="3d")
ax.computed_zorder = False
faces = []
faces += box_faces(1, 2, 0, 3, 6, 4)       # left tower
faces += box_faces(6, 2, 0, 3, 6, 4)       # right tower
faces += box_faces(4, 3.5, 2.6, 2, 3, 1.0)   # sky bridge between them
ax.add_collection3d(Poly3DCollection(faces, facecolor=CORNER, edgecolor=NAVY, lw=0.6, alpha=0.9))
ax.plot([5, 5], [5, 5], [0, 5.5], color=CLAY, lw=1.8, ls="--", zorder=10)
ax.scatter([5, 5], [5, 5], [2.6, 3.6], color=CLAY, s=45, depthshade=False, zorder=11)
ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.set_zlim(0, 6)
clean3d(ax, "True 3D (multipatch)")
ax.text2D(0.5, -0.02, "A bridge: two z values at one x, y", transform=ax.transAxes, ha="center", fontsize=10)

ax = fig.add_subplot(1, 3, 3, projection="3d")
nx, ny, nz = 8, 8, 6
filled = np.ones((nx, ny, nz), dtype=bool)
filled[5:, 5:, 3:] = False              # cut away a corner to show the inside
colors = np.empty(filled.shape, dtype=object)
kk = np.arange(nz)[None, None, :] + 0 * np.arange(nx)[:, None, None] + 0 * np.arange(ny)[None, :, None]
lens = (np.add.outer(np.arange(nx), np.arange(ny))[:, :, None] / 14.0 + 0 * kk)
for i in range(nx):
    for j in range(ny):
        for k in range(nz):
            if k >= 4:
                colors[i, j, k] = SAND                 # sandy layer near the surface
            elif k >= 2 and lens[i, j, k] > 0.45:
                colors[i, j, k] = BLUE                 # water-bearing sand lens
            elif k >= 2:
                colors[i, j, k] = GINKGO
            else:
                colors[i, j, k] = BASIN                # bedrock
ax.voxels(filled, facecolors=colors, edgecolor="white", lw=0.3)
clean3d(ax, "Voxels (volumetric)")
ax.text2D(0.5, -0.02, "A value in every cube of the volume", transform=ax.transAxes, ha="center", fontsize=10)
handles = [Line2D([], [], marker="s", ls="", color=c, markersize=9, label=l)
           for c, l in [(SAND, "Sandy soil"), (GINKGO, "Clay"), (BLUE, "Water-bearing sand"), (BASIN, "Bedrock")]]
fig.legend(handles=handles, loc="lower right", bbox_to_anchor=(0.98, -0.04), ncol=4, frameon=False, fontsize=9.5)
fig.subplots_adjust(wspace=0.02)
save(fig, f"{OUT}/dimensions.png")


# 2. Levels of detail, LOD0 to LOD4 ---------------------------------------------
def gable(x0, y0, dx, dy, z_eave, z_ridge):
    """Two roof planes and two gable ends, ridge along y."""
    xm = x0 + dx / 2
    y1 = y0 + dy
    return [
        [(x0, y0, z_eave), (xm, y0, z_ridge), (xm, y1, z_ridge), (x0, y1, z_eave)],
        [(x0 + dx, y0, z_eave), (xm, y0, z_ridge), (xm, y1, z_ridge), (x0 + dx, y1, z_eave)],
        [(x0, y0, z_eave), (x0 + dx, y0, z_eave), (xm, y0, z_ridge)],
        [(x0, y1, z_eave), (x0 + dx, y1, z_eave), (xm, y1, z_ridge)],
    ]


def walls(x0, y0, dx, dy, h):
    return [f for i, f in enumerate(box_faces(x0, y0, 0, dx, dy, h)) if i >= 2]


W, D, H, R = 6.0, 9.0, 5.0, 7.5
fig = plt.figure(figsize=(13, 3.6))
titles = ["LOD0\nFootprint", "LOD1\nBlock model", "LOD2\nRoof shapes", "LOD3\nFacade detail", "LOD4\nInterior"]
for n in range(5):
    ax = fig.add_subplot(1, 5, n + 1, projection="3d")
    ax.computed_zorder = False
    ax.view_init(elev=24, azim=-58)
    if n == 0:
        ax.add_collection3d(Poly3DCollection([[(0, 0, 0), (W, 0, 0), (W, D, 0), (0, D, 0)]],
                                             facecolor=CORNER, edgecolor=NAVY, lw=1))
    elif n == 1:
        ax.add_collection3d(Poly3DCollection(box_faces(0, 0, 0, W, D, 6.2), facecolor=CORNER, edgecolor=NAVY, lw=0.8))
    else:
        alpha = 0.25 if n == 4 else 1.0
        ax.add_collection3d(Poly3DCollection(walls(0, 0, W, D, H), facecolor=CORNER, edgecolor=NAVY, lw=0.8, alpha=alpha))
        ax.add_collection3d(Poly3DCollection(gable(0, 0, W, D, H, R), facecolor=CLAY, edgecolor=NAVY, lw=0.8, alpha=0.9 if n < 4 else 0.35))
        if n >= 3:
            win = []
            for yy in (1.2, 3.9, 6.6):
                for zz in (0.9, 3.0):
                    win.append([(W + 0.03, yy, zz), (W + 0.03, yy + 1.2, zz), (W + 0.03, yy + 1.2, zz + 1.2), (W + 0.03, yy, zz + 1.2)])
            for xx in (1.0, 3.8):
                win.append([(xx, -0.03, 3.0), (xx + 1.2, -0.03, 3.0), (xx + 1.2, -0.03, 4.2), (xx, -0.03, 4.2)])
            win.append([(2.4, -0.03, 0), (3.6, -0.03, 0), (3.6, -0.03, 2.1), (2.4, -0.03, 2.1)])   # door
            ax.add_collection3d(Poly3DCollection(win, facecolor=BLUE if n == 3 else WATER, edgecolor=NAVY, lw=0.5,
                                                 alpha=1.0 if n == 3 else 0.5))
            ax.add_collection3d(Poly3DCollection(box_faces(4.2, 6.0, 5.6, 0.8, 0.8, 2.6), facecolor=BASIN, edgecolor=NAVY, lw=0.5,
                                                 alpha=1.0 if n == 3 else 0.4))
        if n == 4:
            floors = [[(0, 0, z), (W, 0, z), (W, D, z), (0, D, z)] for z in (0.02, 2.5)]
            ax.add_collection3d(Poly3DCollection(floors, facecolor=GINKGO, edgecolor=NAVY, lw=0.6, alpha=0.9))
            inner = [[(0, 4.5, 0), (W, 4.5, 0), (W, 4.5, 2.5), (0, 4.5, 2.5)],
                     [(3.0, 0, 2.5), (3.0, D, 2.5), (3.0, D, H), (3.0, 0, H)]]
            ax.add_collection3d(Poly3DCollection(inner, facecolor=DOGWOOD, edgecolor=PINE, lw=0.6, alpha=0.9))
            stairs = []
            for s in range(5):
                stairs += box_faces(4.8, 0.6 + s * 0.5, 0, 0.9, 0.5, 0.5 * (s + 1))
            ax.add_collection3d(Poly3DCollection(stairs, facecolor=POPLAR, edgecolor=NAVY, lw=0.3))
    ax.set_xlim(-1.5, 7.5); ax.set_ylim(-0.5, 9.5); ax.set_zlim(0, 9)
    ax.set_box_aspect((1, 1.1, 1))
    ax.set_axis_off()
    ax.set_title(titles[n], fontsize=12, pad=-2)
fig.subplots_adjust(wspace=0.0, left=0, right=1)
save(fig, f"{OUT}/lod.png")


# 3. Building heights from lidar: DSM minus DEM, then a statistic per footprint --
x = np.arange(0, 300.0, 0.5)                       # a 300 m transect, a sample every 0.5 m
ground = 148 - 0.035 * x + 1.2 * np.sin(x / 45)     # gently falling ground (m above NAVD 88)
dsm = ground + np.abs(rng.normal(0, 0.08, x.size))  # bare ground: first return is the ground
buildings = [  # (start, end, roof height above ground, label)
    (30, 80, 12.0, "A"),
    (120, 175, 18.0, "B"),
    (215, 260, 7.0, "C"),
]
for s, e, h, _ in buildings:
    m = (x >= s) & (x < e)
    dsm[m] = ground[m] + h + rng.normal(0, 0.12, m.sum())
# a parapet and a rooftop antenna on building B
mB = (x >= 120) & (x < 175)
dsm[mB & (x < 121.5)] += 1.2
dsm[mB & (x > 173.5)] += 1.2
dsm[(x >= 151) & (x < 152)] += 9.0
# a big oak whose crown hangs over the west half of building C, and trees between buildings
def crown(center, radius, height):
    d = np.abs(x - center)
    return np.where(d < radius, height * np.sqrt(np.clip(1 - (d / radius) ** 2, 0, 1)), 0)
for c, r, h in [(100, 9, 15.0), (196, 7, 11.0), (222, 11, 19.0), (283, 8, 13.0)]:
    dsm = np.maximum(dsm, ground + crown(c, r, h) + np.abs(rng.normal(0, 0.4, x.size)) * (crown(c, r, h) > 0))
ndsm = dsm - ground

stats = []
for s, e, h, lab in buildings:
    v = ndsm[(x >= s) & (x < e)]
    stats.append((lab, h, v.max(), np.percentile(v, 90), np.median(v)))
    print(f"building {lab}: true roof {h:.1f} m; max {v.max():.1f}; 90th pct {np.percentile(v, 90):.1f}; median {np.median(v):.1f}")

fig, (a1, a2) = plt.subplots(2, 1, figsize=(10, 6.4), sharex=True, gridspec_kw={"height_ratios": [1.25, 1]})
a1.fill_between(x, 120, ground, color=LAND, zorder=0)
a1.plot(x, dsm, color=PINE, lw=1.1, label="First-return surface (DSM)")
a1.plot(x, ground, color=NAVY, lw=1.8, label="Bare-earth ground (DEM)")
for s, e, h, lab in buildings:
    a1.axvspan(s, e, color=CORNER, alpha=0.45, lw=0, zorder=0)
    a1.text((s + e) / 2, 121.5, f"Footprint {lab}", ha="center", fontsize=9.5, color=BASIN)
a1.set_ylim(120, 182)
a1.set_ylabel("Elevation (m)")
a1.legend(loc="upper left", frameon=False, fontsize=9.5, ncol=2)
a1.annotate("Antenna", xy=(151.5, ground[303] + 27), xytext=(158, 168), fontsize=9.5,
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.8))
a1.annotate("Oak over roof", xy=(224, 155), xytext=(250, 165), fontsize=9.5,
            arrowprops=dict(arrowstyle="->", color=NAVY, lw=0.8))
a1.spines[["top", "right"]].set_visible(False)

a2.fill_between(x, 0, ndsm, color=DOGWOOD, lw=0)
a2.plot(x, ndsm, color=PINE, lw=0.9)
for (s, e, h, lab), (_, _, vmax, p90, med) in zip(buildings, stats):
    a2.axvspan(s, e, color=CORNER, alpha=0.45, lw=0, zorder=0)
    a2.hlines(vmax, s, e, color=CLAY, lw=1.6, ls=":")
    a2.hlines(p90, s, e, color=NAVY, lw=2.0)
    a2.hlines(med, s, e, color=POPLAR, lw=2.0, ls="--")
a2.set_ylabel("Height above\nground (m)")
a2.set_xlabel("Distance along the transect (m)")
a2.set_ylim(0, 33)
a2.spines[["top", "right"]].set_visible(False)
handles = [Line2D([], [], color=CLAY, lw=1.6, ls=":", label="Maximum"),
           Line2D([], [], color=NAVY, lw=2.0, label="90th percentile"),
           Line2D([], [], color=POPLAR, lw=2.0, ls="--", label="Median")]
a2.legend(handles=handles, loc="upper right", frameon=False, fontsize=9.5, ncol=3, title="Statistic within each footprint",
          title_fontsize=9.5)
fig.tight_layout()
save(fig, f"{OUT}/heights.png")


# 4. Shadows of a 27 m building in Chapel Hill ----------------------------------
LAT = np.radians(35.91)


def sun(day, hour):
    """Solar altitude and azimuth (degrees, azimuth clockwise from north) at solar time."""
    decl = np.radians(23.44) * np.sin(np.radians(360 / 365 * (284 + day)))
    ha = np.radians(15 * (hour - 12))
    sin_alt = np.sin(LAT) * np.sin(decl) + np.cos(LAT) * np.cos(decl) * np.cos(ha)
    alt = np.arcsin(sin_alt)
    cos_az = (np.sin(decl) - np.sin(alt) * np.sin(LAT)) / (np.cos(alt) * np.cos(LAT))
    az = np.degrees(np.arccos(np.clip(cos_az, -1, 1)))
    az = np.where(np.asarray(ha) > 0, 360 - az, az)
    return np.degrees(alt), az


HB = 27.0                       # a hypothetical eight-story building, 27 m tall
fp = np.array([(0, 0), (30, 0), (30, 20), (0, 20)], dtype=float)   # 30 m (east-west) by 20 m footprint
cases = [("Dec 21, 10:00", 355, 10, BERRY), ("Dec 21, 12:00", 355, 12, NAVY), ("Dec 21, 14:00", 355, 14, PINE),
         ("Mar 20, 12:00", 79, 12, POPLAR), ("Jun 21, 12:00", 172, 12, GINKGO)]
fig, (a1, a2) = plt.subplots(1, 2, figsize=(12, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
for lab, day, hr, col in cases[::-1]:
    alt, az = sun(day, hr)
    L = HB / np.tan(np.radians(alt))
    sx, sy = -L * np.sin(np.radians(az)), -L * np.cos(np.radians(az))   # shadow points away from the sun
    pts = np.vstack([fp, fp + (sx, sy)])
    # the shadow outline is the convex hull of the footprint and its shifted copy
    from matplotlib.path import Path  # noqa
    c = pts.mean(axis=0)
    ang = np.arctan2(pts[:, 1] - c[1], pts[:, 0] - c[0])
    hull = []
    for p in pts[np.argsort(ang)]:
        hull.append(p)
        while len(hull) >= 3:
            (x1, y1), (x2, y2), (x3, y3) = hull[-3], hull[-2], hull[-1]
            if (x2 - x1) * (y3 - y1) - (y2 - y1) * (x3 - x1) <= 0:
                hull.pop(-2)
            else:
                break
    a1.add_patch(MplPolygon(hull, closed=True, facecolor=col, alpha=0.35, edgecolor=col, lw=1.4))
    print(f"{lab}: altitude {float(alt):.1f} deg, azimuth {float(az):.0f} deg, shadow {L:.1f} m")
a1.add_patch(MplPolygon(fp, closed=True, facecolor=BASIN, edgecolor=NAVY, lw=1.2, zorder=5))
a1.text(15, 10, "27 m\nbuilding", ha="center", va="center", color="white", fontsize=10, zorder=6)
a1.annotate("", xy=(100, 22), xytext=(100, 2), arrowprops=dict(arrowstyle="-|>", color=NAVY, lw=1.4))
a1.text(100, 24, "N", ha="center", fontsize=12, fontweight="bold")
a1.set_xlim(-120, 110); a1.set_ylim(-5, 80); a1.set_aspect("equal")
a1.set_xlabel("Meters east"); a1.set_ylabel("Meters north")
a1.spines[["top", "right"]].set_visible(False)
a1.legend(handles=[MplPolygon([[0, 0]], facecolor=c, alpha=0.5, edgecolor=c, label=l) for l, _, _, c in cases],
          loc="center left", bbox_to_anchor=(0.0, 0.45), ncol=1, frameon=False, fontsize=9.5, title="Solar time", title_fontsize=9.5)
a1.set_title("Shadow on flat ground")

days = np.arange(1, 366)
alt_noon, _ = sun(days, 12)
a2.plot(days, HB / np.tan(np.radians(alt_noon)), color=NAVY, lw=2)
a2.set_xlabel("Day of the year")
a2.set_ylabel("Shadow length at solar noon (m)")
a2.set_xticks([1, 79, 172, 266, 355], ["Jan 1", "Mar 20", "Jun 21", "Sep 23", "Dec 21"])
a2.set_ylim(0, 50)
a2.grid(axis="y", color=FOG)
a2.spines[["top", "right"]].set_visible(False)
a2.set_title("Noon shadow through the year")
fig.tight_layout()
save(fig, f"{OUT}/shadows.png")
for day, name in [(355, "Dec 21"), (79, "Mar 20"), (172, "Jun 21")]:
    a, _ = sun(day, 12)
    print(f"{name} noon altitude {float(a):.1f}, 27 m shadow {HB / np.tan(np.radians(float(a))):.1f} m")
