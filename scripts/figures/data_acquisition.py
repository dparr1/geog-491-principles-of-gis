"""Figures for Chapter 5, Data Acquisition and Creation (images/data-acquisition/).

Run from the repository root:  python3 scripts/figures/data_acquisition.py
Needs matplotlib and numpy. Every dataset here is simulated with a fixed
seed: the georeferencing fits, geocoding errors, and GNSS fixes are computed
from made-up points, not measured.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch, Rectangle, Circle

OUT = "images/data-acquisition"
os.makedirs(OUT, exist_ok=True)


# ---------------------------------------------------------------------------
# 1. Georeferencing: residuals of an affine fit, and control-point RMS
#    versus independent checkpoint error for transformations of rising order
# ---------------------------------------------------------------------------
def poly_terms(u, v, order):
    """Design matrix for a polynomial transformation of the given order."""
    cols = [np.ones_like(u)]
    for total in range(1, order + 1):
        for i in range(total + 1):
            cols.append(u ** (total - i) * v ** i)
    return np.column_stack(cols)


def fit_poly(src, dst, order):
    A = poly_terms(src[:, 0], src[:, 1], order)
    cx, *_ = np.linalg.lstsq(A, dst[:, 0], rcond=None)
    cy, *_ = np.linalg.lstsq(A, dst[:, 1], rcond=None)
    return cx, cy


def apply_poly(c, src, order):
    A = poly_terms(src[:, 0], src[:, 1], order)
    return np.column_stack([A @ c[0], A @ c[1]])


def georef():
    rng = np.random.default_rng(3)
    # A scanned sheet 6000 x 5000 pixels covering about 3 km x 2.5 km of
    # Durham, in NC State Plane meters. True relation: affine (scale, small
    # rotation) plus gentle paper shrinkage and warping, plus drafting and
    # clicking error of a few meters at every point.
    def truth(px):
        u, v = px[:, 0] / 6000, px[:, 1] / 5000
        sx, sy, th = 0.5, -0.5, np.radians(1.2)
        x0, y0 = 620000.0, 247000.0
        x = x0 + sx * (px[:, 0] * np.cos(th) - px[:, 1] * np.sin(th))
        y = y0 + sy * (px[:, 0] * np.sin(th) + px[:, 1] * np.cos(th))
        x += 9 * u * v - 4 * u ** 2          # shrinkage and warping, meters
        y += 7 * u * v + 5 * v ** 2
        return np.column_stack([x, y])

    n_gcp, n_chk = 12, 8
    gcp_px = np.column_stack([rng.uniform(300, 5700, n_gcp), rng.uniform(300, 4700, n_gcp)])
    chk_px = np.column_stack([rng.uniform(300, 5700, n_chk), rng.uniform(300, 4700, n_chk)])
    noise = lambda n: rng.normal(0, 4.0, (n, 2))
    gcp_map = truth(gcp_px) + noise(n_gcp)
    chk_map = truth(chk_px) + noise(n_chk)

    rms, chk = {}, {}
    for order in (1, 2, 3):
        c = fit_poly(gcp_px, gcp_map, order)
        r = apply_poly(c, gcp_px, order) - gcp_map
        e = apply_poly(c, chk_px, order) - chk_map
        rms[order] = np.sqrt(np.mean(np.sum(r ** 2, axis=1)))
        chk[order] = np.sqrt(np.mean(np.sum(e ** 2, axis=1)))
        if order == 1:
            res1 = r
    print("georef: control-point RMS (m)", {k: round(v, 2) for k, v in rms.items()})
    print("georef: checkpoint RMSE (m)", {k: round(v, 2) for k, v in chk.items()})
    print("georef: affine residuals (m)", np.round(np.hypot(*res1.T), 1))

    fig, (a1, a2) = plt.subplots(1, 2, figsize=(13, 5.4), gridspec_kw={"width_ratios": [1.25, 1]})
    ex = 60
    a1.add_patch(Rectangle((gcp_map[:, 0].min() - 250, gcp_map[:, 1].min() - 250),
                           np.ptp(gcp_map[:, 0]) + 500, np.ptp(gcp_map[:, 1]) + 500,
                           fc=SAND, ec=BASIN, lw=0.8, zorder=0))
    for (x, y), (dx, dy) in zip(gcp_map, res1):
        a1.add_patch(FancyArrowPatch((x, y), (x + ex * dx, y + ex * dy), arrowstyle="-|>",
                                     mutation_scale=12, color=CLAY, lw=1.6, zorder=3))
    a1.scatter(gcp_map[:, 0], gcp_map[:, 1], s=60, marker="+", color=NAVY, lw=2, zorder=4,
               label="Control point (map location)")
    for k, ((x, y), (dx, dy)) in enumerate(zip(gcp_map, res1), start=1):
        # put each label on the side away from its residual arrow
        d = np.hypot(dx, dy)
        lx, ly = x - 45 * dx / d, y - 45 * dy / d
        ha, va = ("right" if dx > 0 else "left"), ("top" if dy > 0 else "bottom")
        nudge = {5: (-90, 90, "right", "bottom"), 8: (60, 90, "left", "bottom"),
                 6: (0, 110, "center", "bottom"), 7: (170, -110, "left", "top")}
        if k in nudge:
            ox, oy, ha, va = nudge[k]
            lx, ly = x + ox, y + oy
        a1.text(lx, ly, f"{k}: {d:.1f} m", fontsize=8.5, color=NAVY, zorder=5, ha=ha, va=va)
    a1.plot([], [], color=CLAY, lw=1.6, label=f"Residual, drawn {ex} times longer")
    a1.set_aspect("equal")
    a1.set_xticks([]); a1.set_yticks([])
    a1.set_title(f"(a) First order (affine) fit: total RMS {rms[1]:.1f} m", loc="left")
    a1.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=2, fontsize=9, frameon=False)

    labels = ["First order\n(affine)", "Second order", "Third order"]
    xs = np.arange(3)
    w = 0.36
    b1 = a2.bar(xs - w / 2, [rms[o] for o in (1, 2, 3)], w, color=BLUE, label="Control point RMS")
    b2 = a2.bar(xs + w / 2, [chk[o] for o in (1, 2, 3)], w, color=CLAY, label="Error at 8 checkpoints")
    for bars in (b1, b2):
        for b in bars:
            a2.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.3, f"{b.get_height():.1f}",
                    ha="center", fontsize=9.5, color=NAVY)
    a2.set_xticks(xs, labels)
    a2.set_ylabel("Meters")
    a2.set_ylim(0, max(chk.values()) * 1.25)
    a2.spines[["top", "right"]].set_visible(False)
    a2.set_title("(b) Twelve control points, three transformations", loc="left")
    a2.legend(fontsize=9, frameon=False, loc="upper left")
    save(fig, f"{OUT}/georef-residuals.png")
    return rms, chk


# ---------------------------------------------------------------------------
# 2. Geocoding by interpolation along a street segment
# ---------------------------------------------------------------------------
def geocode():
    rng = np.random.default_rng(55)
    # One block of a made-up street, 200 m long, addresses 100 to 198 on the
    # north (even) side. Lots have uneven frontages; houses sit back from the
    # street at varying depths.
    L = 200.0
    fronts = np.array([14, 14, 16, 40, 12, 12, 14, 30, 12, 12, 24], float)
    fronts = fronts / fronts.sum() * L
    edges = np.concatenate([[0], np.cumsum(fronts)])
    nums = np.array([100, 108, 116, 124, 132, 140, 148, 156, 164, 172, 180])
    lo, hi = 100, 198   # the range runs past the last real house number
    centers = (edges[:-1] + edges[1:]) / 2
    house_x = centers + rng.normal(0, 2.5, len(centers))
    house_x[3] = edges[3] + 10            # the big lot's house is near its west line
    house_y = 18 + rng.uniform(0, 14, len(centers))
    house_y[7] = 40                       # a deep lot
    frac = (nums - lo) / (hi + 2 - lo)
    geo_x = frac * L
    geo_y = np.full_like(geo_x, 8.0)      # side offset from the centerline
    err = np.hypot(house_x - geo_x, house_y - geo_y)
    print("geocode block errors (m):", np.round(err, 1), "median", round(float(np.median(err)), 1),
          "max", round(float(err.max()), 1))

    # Many simulated blocks: town (short, full ranges) vs rural (long roads,
    # few houses, ranges that skip numbers)
    def sim(n_blocks, length, n_houses, skip):
        out = []
        for _ in range(n_blocks):
            pos = np.sort(rng.uniform(0, length, n_houses))
            nums = np.sort(rng.choice(np.arange(0, 100 * skip, 2), n_houses, replace=False))
            g = nums / (100 * skip) * length
            depth = rng.uniform(15, 35 if skip == 1 else 120, n_houses)
            out.append(np.hypot(pos - g, depth - 8))
        return np.concatenate(out)
    town = sim(150, 150.0, 8, 1)
    rural = sim(150, 1000.0, 6, 3)
    print("geocode simulated: n town", town.size, "n rural", rural.size,
          "medians (m): town", round(float(np.median(town)), 1),
          "rural", round(float(np.median(rural)), 1),
          "| 90th pct town", round(float(np.percentile(town, 90)), 1),
          "rural", round(float(np.percentile(rural, 90)), 1))

    fig = plt.figure(figsize=(13, 7.4))
    ax = fig.add_axes([0.04, 0.42, 0.92, 0.55])
    ax.add_patch(Rectangle((-10, -6), L + 20, 12, fc=CORNER, ec="none"))
    ax.plot([-10, L + 10], [0, 0], color="white", lw=1.5, ls=(0, (6, 6)))
    ax.text(-8, -4.6, "Maple Street (made up): address range 100 to 198 on this side", fontsize=9, color=NAVY)
    for k in range(len(fronts)):
        ax.add_patch(Rectangle((edges[k], 8), fronts[k], 46, fc=LAND, ec="white", lw=1.5))
    for k, (hx, hy, gx, gy, n) in enumerate(zip(house_x, house_y, geo_x, geo_y, nums)):
        ax.add_patch(Rectangle((hx - 4, hy - 3.5), 8, 7, fc=PINE, ec=NAVY, lw=0.8, zorder=3))
        ax.plot([gx, hx], [gy, hy], color=CLAY, lw=1.2, zorder=2)
        ax.scatter([gx], [gy], s=34, color=CLAY, ec=NAVY, lw=0.6, zorder=4)
        ax.text(edges[k] + fronts[k] / 2, 56.5, str(n), ha="center", fontsize=9, color=NAVY)
    ax.scatter([], [], marker="s", s=50, color=PINE, ec=NAVY, label="House (true location)")
    ax.scatter([], [], s=34, color=CLAY, ec=NAVY, label="Geocoded point (interpolated, 8 m offset)")
    ax.plot([], [], color=CLAY, lw=1.2, label="Positional error")
    ax.set_xlim(-12, L + 12); ax.set_ylim(-8, 62); ax.set_aspect("equal"); ax.axis("off")
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3, fontsize=9.5, frameon=False)
    ax.set_title(f"(a) One block: median error {np.median(err):.0f} m, largest {err.max():.0f} m", loc="left")

    bx = fig.add_axes([0.08, 0.06, 0.86, 0.26])
    bins = np.arange(0, 610, 10)
    bx.hist(town, bins=bins, color=BLUE, alpha=0.85, label=f"Town blocks (median {np.median(town):.0f} m)")
    bx.hist(np.minimum(rural, 605), bins=bins, color=POPLAR, alpha=0.7, label=f"Rural roads (median {np.median(rural):.0f} m)")
    bx.set_xlabel("Distance from geocoded point to house (m); the last bar holds everything over 600 m")
    bx.set_ylabel("Addresses")
    bx.spines[["top", "right"]].set_visible(False)
    bx.legend(fontsize=9.5, frameon=False)
    bx.set_title(f"(b) {town.size:,} simulated town addresses and {rural.size:,} rural addresses", loc="left")
    save(fig, f"{OUT}/geocode-error.png")


# ---------------------------------------------------------------------------
# 3. GNSS fixes at one point from three kinds of receiver (simulated)
# ---------------------------------------------------------------------------
def gnss():
    rng = np.random.default_rng(12)
    n = 300
    # phone: a few meters of noise plus a multipath pull toward a building
    phone = rng.normal(0, 2.6, (n, 2)) + np.array([1.5, -0.8])
    phone[: n // 6] += rng.normal([4, -3], 1.5, (n // 6, 2))
    sbas = rng.normal(0, 0.8, (n, 2)) + np.array([0.3, 0.2])
    rtk = rng.normal(0, 0.012, (n, 2))
    sets = [("Phone, under some trees", phone, CLAY),
            ("Mapping receiver with SBAS", sbas, BLUE),
            ("Survey receiver with RTK", rtk, PINE)]
    fig, axes = plt.subplots(1, 3, figsize=(13, 4.6))
    for ax, (name, p, col) in zip(axes, sets):
        cm = name.startswith("Survey")
        unit, lim = ("cm", 5) if cm else ("m", 12)
        r95_m = np.percentile(np.hypot(*p.T), 95)
        if cm:
            p = p * 100
        r = np.hypot(*p.T)
        r95 = np.percentile(r, 95)
        ax.scatter(p[:, 0], p[:, 1], s=7, color=col, alpha=0.6)
        ax.add_patch(Circle((0, 0), r95, fill=False, ec=NAVY, lw=1.2, ls="--"))
        ax.scatter([0], [0], marker="+", s=120, color=NAVY, lw=2, zorder=4)
        ax.set_xlim(-lim, lim); ax.set_ylim(-lim, lim); ax.set_aspect("equal")
        ax.set_title(name + ("\n(note: scale in centimeters)" if cm else ""), fontsize=11.5)
        txt = f"95% within {r95:.1f} {unit}"
        ax.text(0.03, 0.04, txt, transform=ax.transAxes, fontsize=10, color=NAVY)
        ax.set_xlabel(f"East error ({unit})")
        print("gnss", name, "95% radius (m)", round(float(r95_m), 3))
    axes[0].set_ylabel("North error (m)")
    save(fig, f"{OUT}/gnss-fixes.png")


# ---------------------------------------------------------------------------
# 4. Four ways to get data (kept from the earlier edition)
# ---------------------------------------------------------------------------
def access_ladder():
    rows = [
        ("1  Download a file", "zip / CSV",
         "You get the whole dataset (zipped shapefile, CSV, GeoTIFF).\nYours to keep and rerun, but large, and it can go out of date.", PINE),
        ("2  Use a web service", "map / feature\nservice",
         "The service sends what you ask to see, such as features in the view.\nAlways current, but only while the service stays online.", BLUE),
        ("3  Query an API", "request ->\nJSON",
         "You send a request with parameters; it returns just the rows and fields.\nThe request is an exact, repeatable record of what you asked for.", CLAY),
        ("4  Read a cloud-native file", "COG, GeoParquet,\nZarr",
         "Software reads only the parts it needs over the web,\nsuch as a few tiles of a 2 GB scene. The rest is never downloaded.", DUSK),
    ]
    fig, ax = plt.subplots(figsize=(14, 6.4))
    ax.set_xlim(0, 14); ax.set_ylim(0, 6.6); ax.axis("off")
    for i, (label, icon, note, col) in enumerate(rows):
        y = 5.2 - i * 1.5
        ax.add_patch(FancyBboxPatch((0.2, y), 3.3, 1.1, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=col, ec=NAVY, lw=1.2))
        ax.text(1.85, y + 0.55, label, ha="center", va="center", fontsize=12, fontweight="bold", color="white")
        ax.add_patch(FancyBboxPatch((3.8, y + 0.1), 1.9, 0.9, boxstyle="round,pad=0.02,rounding_size=0.1",
                                    fc=FOG, ec=NAVY, lw=1))
        ax.text(4.75, y + 0.55, icon, ha="center", va="center", fontsize=9.5, family="DejaVu Sans Mono", color=NAVY)
        ax.text(6.0, y + 0.55, note, va="center", fontsize=10.5, color=NAVY)
    ax.add_patch(FancyArrowPatch((13.7, 6.1), (13.7, 0.4), arrowstyle="-|>", mutation_scale=18, color=NAVY, lw=1.5))
    ax.text(13.55, 3.25, "less downloaded,\nmore dependence on\nthe provider", rotation=90, ha="right", va="center",
            fontsize=9.5, color=NAVY)
    save(fig, f"{OUT}/access-ladder.png")


if __name__ == "__main__":
    georef()
    geocode()
    gnss()
    access_ladder()
