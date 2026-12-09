"""Diagrams for Chapter 2, Geodesy, Datums, and Projections in Depth
(images/geodesy-datums-projections/).

Run from the repository root:  python3 scripts/figures/geodesy_datums_projections.py
Needs matplotlib, numpy and pyproj. Scale factors are calculated with the PROJ
library (pyproj), so rerunning gives the same images.
"""
import os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from pyproj import CRS, Proj, Geod, Transformer
from matplotlib.patches import Polygon as Poly
import matplotlib.patheffects as pe

OUT = "images/geodesy-datums-projections"
os.makedirs(OUT, exist_ok=True)

TOWNS = {  # approximate town centers, degrees
    "Murphy": (-84.023, 35.088), "Asheville": (-82.554, 35.595),
    "Charlotte": (-80.843, 35.227), "Chapel Hill": (-79.051, 35.912),
    "Raleigh": (-78.639, 35.780), "Wilmington": (-77.945, 34.226),
    "Manteo": (-75.668, 35.908),
}


def realizations_timeline():
    fig, ax = plt.subplots(figsize=(10, 4.2))
    nad = [(1927, "NAD27"), (1986, "NAD83\n(1986)"), (1994, "NAD83\n(HARN)"),
           (2007, "NAD83\n(NSRS2007)"), (2012, "NAD83\n(2011)"), (2026, "NATRF2022\n(beta)")]
    wgs = [(1987, "WGS 84\n(original)"), (2002, "WGS 84\n(G1150)"),
           (2013, "WGS 84\n(G1762)"), (2016, "ITRF2014")]
    ax.axhline(1, color=CORNER, lw=6, zorder=0)
    ax.axhline(0, color=CORNER, lw=6, zorder=0)
    for i, (x, lab) in enumerate(nad):
        c = PINE if "NATRF" in lab else NAVY
        up = 1.22 + (0.42 if i % 2 == 0 and i > 0 else 0)
        ax.plot(x, 1, "o", ms=13, color=c, mec="white", mew=2)
        ax.plot([x, x], [1.08, up - 0.02], color=CORNER, lw=0.8, zorder=0)
        ax.text(x, up, lab, ha="center", va="bottom", fontsize=9, color=c)
    for i, (x, lab) in enumerate(wgs):
        dn = -0.22 - (0.42 if i % 2 == 1 else 0)
        ax.plot(x, 0, "o", ms=13, color=BLUE, mec="white", mew=2)
        ax.plot([x, x], [-0.08, dn + 0.02], color=CORNER, lw=0.8, zorder=0)
        ax.text(x, dn, lab, ha="center", va="top", fontsize=9, color=NAVY)
    ax.annotate("", xy=(1984, 0.86), xytext=(1929, 0.86),
                arrowprops=dict(arrowstyle="->", color=CLAY, lw=1.6))
    ax.text(1956, 0.72, "10 to 100 m", ha="center", fontsize=9, color=CLAY, fontweight="bold")
    ax.annotate("", xy=(2010.5, 0.86), xytext=(1988, 0.86),
                arrowprops=dict(arrowstyle="->", color=POPLAR, lw=1.6))
    ax.text(1999, 0.72, "centimeters to about 1 m", ha="center", fontsize=9, color=POPLAR)
    ax.annotate("", xy=(2013, 0.12), xytext=(2012, 0.88),
                arrowprops=dict(arrowstyle="<->", color=BERRY, lw=1.6))
    ax.text(2013.6, 0.5, "1 to 2 m", ha="left", va="center", fontsize=9, color=BERRY, fontweight="bold")
    ax.text(1918, 1, "North American\n(plate-fixed)", ha="right", va="center", fontsize=10, fontweight="bold")
    ax.text(1918, 0, "Global\n(Earth-centered)", ha="right", va="center", fontsize=10, fontweight="bold")
    ax.set_xlim(1897, 2032)
    ax.set_ylim(-1.3, 2.25)
    ax.set_xticks([1930, 1950, 1970, 1990, 2010, 2030])
    for s in ("left", "right", "top"):
        ax.spines[s].set_visible(False)
    ax.set_yticks([])
    ax.set_title("Datums are realized again and again", loc="left")
    save(fig, f"{OUT}/realizations-timeline.png")


def scale_error_nc():
    lon = np.linspace(-84.32, -75.46, 220)
    lat = np.linspace(33.84, 36.59, 110)
    LO, LA = np.meshgrid(lon, lat)
    panels = [
        (32119, "NC State Plane (EPSG:32119)", "parallel"),
        (26917, "UTM zone 17N (EPSG:26917)", "parallel"),
        (5070, "Conus Albers (EPSG:5070), east-west", "parallel"),
    ]
    fig, axes = plt.subplots(3, 1, figsize=(9.5, 10.5))
    for ax, (epsg, title, which) in zip(axes, panels):
        f = Proj(CRS(epsg)).get_factors(LO, LA)
        ppm = (getattr(f, which + "_scale") - 1) * 1e6
        if ppm.min() < 0 < ppm.max():
            norm = TwoSlopeNorm(vcenter=0, vmin=ppm.min(), vmax=ppm.max())
            im = ax.pcolormesh(LO, LA, ppm, cmap="RdBu_r", norm=norm, shading="auto")
            ax.contour(LO, LA, ppm, levels=[0], colors=NAVY, linewidths=1.2, linestyles="--")
        else:
            im = ax.pcolormesh(LO, LA, ppm, cmap="Blues_r", shading="auto")
        for name, (x, y) in TOWNS.items():
            ax.plot(x, y, "o", color=NAVY, ms=4, mec="white", mew=0.8)
            dx, ha = (-0.12, "right") if name == "Manteo" else (0.12, "left")
            ax.text(x + dx, y + 0.08, name, fontsize=8, color=NAVY, ha=ha,
                    path_effects=[pe.withStroke(linewidth=2.5, foreground="white")])
        ax.set_title(f"{title}: {ppm.min():,.0f} to {ppm.max():,.0f} ppm", loc="left", fontsize=11)
        ax.set_aspect(1 / np.cos(np.radians(35.2)))
        ax.set_xlabel("Longitude (°)")
        ax.set_ylabel("Latitude (°)")
        cb = fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02)
        cb.set_label("Scale error (ppm)", fontsize=9)
    fig.tight_layout()
    save(fig, f"{OUT}/scale-error-nc.png")


def grid_ground():
    fig, ax = plt.subplots(figsize=(10, 4.6))
    x = np.linspace(-1, 1, 400)
    ell = 0.55 - 0.35 * x ** 2              # ellipsoid arc
    ax.plot(x, ell, color=PINE, lw=2.5, label="Ellipsoid")
    ax.plot(x, np.full_like(x, 0.44), color=BLUE, lw=2.5, label="Projection surface (grid)")
    terr = ell + 0.28 + 0.08 * np.sin(6 * x) + 0.03 * np.sin(17 * x + 1)
    ax.fill_between(x, ell, terr, color=LAND, alpha=0.8, lw=0)
    ax.plot(x, terr, color=BASIN, lw=1.5, label="Terrain (ground)")
    # standard lines
    for sx in (-np.sqrt(0.11 / 0.35), np.sqrt(0.11 / 0.35)):
        ax.plot(sx, 0.44, "o", color=NAVY, ms=7)
    ax.text(0, 0.30, "standard lines: scale factor = 1", ha="center", fontsize=9, color=NAVY)
    # two points, rays from earth center (below)
    c = (0, -3.2)
    for px in (-0.34, 0.34):
        ax.plot([c[0], px * 1.25], [c[1], 0.9], color=CORNER, lw=1, zorder=0)
    xs = (-0.34, 0.34)
    def y_at(f, xv):
        return np.interp(xv, x, f)
    # points where rays cross each surface
    def cross(yfun):
        pts = []
        for px in xs:
            # ray x(y) = px*1.25*(y-c1)/(0.9-c1)
            yy = np.linspace(0, 1.2, 2000)
            rx = px * 1.25 * (yy - c[1]) / (0.9 - c[1])
            d = yy - yfun(rx)
            i = np.argmin(abs(d))
            pts.append((rx[i], yy[i]))
        return pts
    for f, col, lab, dy in [(lambda v: y_at(terr, v), BASIN, "ground", 0.05),
                            (lambda v: y_at(ell, v), PINE, "geodesic", 0.06),
                            (lambda v: np.full_like(v, 0.44), BLUE, "grid", -0.07)]:
        (x1, y1), (x2, y2) = cross(f)
        ax.plot([x1, x2], [y1, y2], "o", color=col, ms=6)
        ax.annotate("", xy=(x2, y2 + dy), xytext=(x1, y1 + dy),
                    arrowprops=dict(arrowstyle="<->", color=col, lw=1.4))
        ax.text(x2 + 0.04, y2 + dy, lab, color=col, fontsize=10, fontweight="bold", va="center")
    ax.set_xlim(-1, 1.15)
    ax.set_ylim(0.15, 1.0)
    ax.axis("off")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, frameon=False, fontsize=9)
    ax.set_title("Ground, geodesic, and grid distance between the same two points", loc="left")
    save(fig, f"{OUT}/grid-ground.png")


def tissot():
    """Tissot's indicatrix over North America in three projections. Each ellipse
    is a real circle of 150 km radius on the GRS 80 ellipsoid (computed with a
    geodesic), projected point by point, so nothing is drawn by formula."""
    geod = Geod(ellps="GRS80")
    panels = [
        ("+proj=merc +ellps=GRS80", "Mercator (conformal)",
         "Circles stay circles, but grow toward the pole"),
        ("+proj=aea +lat_1=29.5 +lat_2=45.5 +lat_0=23 +lon_0=-96 +ellps=GRS80",
         "Albers equal-area conic", "Every ellipse has the same area, but shapes stretch"),
        ("+proj=eqc +ellps=GRS80", "Equirectangular (neither)",
         "North-south scale is true; east-west scale grows"),
    ]
    lons = np.arange(-130, -59, 10)
    lats = np.arange(20, 71, 10)
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 5.4))
    for ax, (proj4, title, sub) in zip(axes, panels):
        tr = Transformer.from_crs("EPSG:4326", proj4, always_xy=True)
        pr = Proj(proj4)
        # graticule
        for lo in np.arange(-130, -59, 10):
            la = np.linspace(18, 72, 100)
            x, y = tr.transform(np.full_like(la, lo), la)
            ax.plot(np.array(x) / 1e3, np.array(y) / 1e3, color=CORNER, lw=0.8, zorder=0)
        for la in np.arange(20, 71, 10):
            lo = np.linspace(-132, -58, 100)
            x, y = tr.transform(lo, np.full_like(lo, la))
            ax.plot(np.array(x) / 1e3, np.array(y) / 1e3, color=CORNER, lw=0.8, zorder=0)
            if ax is axes[0]:
                ax.text(np.array(x)[0] / 1e3 - 150, np.array(y)[0] / 1e3, f"{la}°N",
                        fontsize=8, ha="right", va="center", color=BASIN)
        az = np.linspace(0, 360, 73)
        for la in lats:
            for lo in lons:
                ex, ey, _ = geod.fwd(np.full_like(az, lo, dtype=float),
                                     np.full_like(az, la, dtype=float), az,
                                     np.full_like(az, 150_000.0))
                x, y = tr.transform(ex, ey)
                f = pr.get_factors(lo, la)
                ax.add_patch(Poly(np.column_stack([x, y]) / 1e3, closed=True,
                                  fc=BLUE, alpha=0.55, ec=NAVY, lw=0.7))
            if la in (30, 60):
                xx, yy = tr.transform(-60, la)
                ax.text(xx / 1e3 + 420, yy / 1e3, f"area ×{f.areal_scale:.2f}",
                        fontsize=8, va="center", color=NAVY)
        ax.set_aspect("equal")
        ax.axis("off")
        ax.set_title(title, loc="left", fontsize=12)
        ax.text(0, -0.02, sub, transform=ax.transAxes, fontsize=9, color=BASIN, va="top")
    fig.suptitle("Tissot's indicatrix: the same 150 km circles in three projections",
                 x=0.01, ha="left", fontsize=13, fontweight="bold", color=NAVY)
    fig.tight_layout()
    save(fig, f"{OUT}/tissot.png")


if __name__ == "__main__":
    realizations_timeline()
    scale_error_nc()
    grid_ground()
    tissot()
