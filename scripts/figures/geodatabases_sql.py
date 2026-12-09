"""Diagrams for Chapter 4, Spatial Databases and Data Management
(images/geodatabases-sql/).

Run from the repository root:  python3 scripts/figures/geodatabases_sql.py
Needs matplotlib and numpy. The checkpoint errors are simulated with a fixed
seed, so rerunning gives the same images.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

OUT = "images/geodatabases-sql"
os.makedirs(OUT, exist_ok=True)


def table(ax, x, y, name, fields, w=2.9, color=BLUE):
    """Draw a table box with its top-left at (x, y). fields: (name, key) with key in '', 'PK', 'FK'."""
    rh = 0.42
    h = rh * (len(fields) + 1)
    ax.add_patch(FancyBboxPatch((x, y - h), w, h, boxstyle="round,pad=0.02,rounding_size=0.06",
                                fc="white", ec=NAVY, lw=1.5))
    ax.add_patch(Rectangle((x, y - rh), w, rh, fc=color, ec=NAVY, lw=1.5))
    ax.text(x + w / 2, y - rh / 2, name, ha="center", va="center", fontsize=11.5,
            fontweight="bold", color="white" if color in (NAVY, PINE, BLUE) else NAVY)
    anchors = {}
    for i, (f, k) in enumerate(fields):
        yy = y - rh * (i + 1.5)
        if k:
            ax.text(x + 0.12, yy, k, va="center", fontsize=8.5, fontweight="bold",
                    color=CLAY if k == "PK" else PINE)
        ax.text(x + 0.55, yy, f, va="center", fontsize=10, family="DejaVu Sans Mono")
        anchors[f] = (x, x + w, yy)
    return anchors


def link(ax, a, b, rad=0.0):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=NAVY, lw=1.3,
                                 connectionstyle=f"arc3,rad={rad}"))


def gtfs_schema():
    fig, ax = plt.subplots(figsize=(13, 6.6))
    st = table(ax, 0.2, 5.6, "stop_times.txt",
               [("trip_id", "FK"), ("stop_id", "FK"), ("stop_sequence", ""),
                ("arrival_time", ""), ("departure_time", "")], w=3.3, color=POPLAR)
    s = table(ax, 5.0, 6.2, "stops.txt",
              [("stop_id", "PK"), ("stop_name", ""), ("stop_lat", ""), ("stop_lon", "")])
    t = table(ax, 5.0, 3.2, "trips.txt",
              [("trip_id", "PK"), ("route_id", "FK"), ("service_id", "FK")])
    r = table(ax, 9.6, 4.6, "routes.txt",
              [("route_id", "PK"), ("route_short_name", ""), ("route_type", "")], w=3.2)
    c = table(ax, 9.6, 2.0, "calendar.txt",
              [("service_id", "PK"), ("monday ... sunday", ""), ("start_date", ""), ("end_date", "")], w=3.2)
    link(ax, (st["stop_id"][1], st["stop_id"][2]), (s["stop_id"][0], s["stop_id"][2]), rad=-0.15)
    link(ax, (st["trip_id"][1], st["trip_id"][2]), (t["trip_id"][0], t["trip_id"][2]), rad=0.25)
    link(ax, (t["route_id"][1], t["route_id"][2]), (r["route_id"][0], r["route_id"][2]), rad=-0.2)
    link(ax, (t["service_id"][1], t["service_id"][2]), (c["service_id"][0], c["service_id"][2]), rad=0.2)
    ax.text(0.2, 0.3, "PK  primary key      FK  foreign key      Arrows run from a foreign key to the primary key it refers to.",
            fontsize=9.5, color=BASIN)
    ax.text(0.2, 2.75, "One row for each time\na trip serves a stop\n(tens of thousands of rows)",
            fontsize=9.5, color=BASIN, va="top")
    ax.set_xlim(0, 13); ax.set_ylim(-0.3, 6.5); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/gtfs-schema.png")


def design_schema():
    """A small geodatabase design: a stops feature class with subtypes, an
    inspections table, a relationship class, and two domains."""
    fig, ax = plt.subplots(figsize=(13, 6.9))
    s = table(ax, 0.2, 6.0, "bus_stops  (feature class, points)",
              [("stop_id", "PK"), ("stop_name", ""), ("stop_type", "ST"), ("tph", "D"),
               ("wheelchair", "")], w=4.6, color=BLUE)
    i = table(ax, 8.0, 6.0, "shelter_inspections  (table)",
              [("insp_id", "PK"), ("stop_id", "FK"), ("insp_date", ""), ("condition", "D"),
               ("inspector", "")], w=4.6, color=POPLAR)
    # relationship class
    a = (s["stop_id"][1], s["stop_id"][2]); b = (i["stop_id"][0], i["stop_id"][2])
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=14, color=NAVY, lw=1.6,
                                 connectionstyle="arc3,rad=-0.25"))
    ax.text(6.4, 6.05, "Relationship class StopHasInspections\none stop : many inspections",
            ha="center", va="bottom", fontsize=10, color=NAVY, fontweight="bold")
    ax.text(a[0] + 0.12, a[1] + 0.12, "1", fontsize=11, fontweight="bold", color=CLAY)
    ax.text(b[0] - 0.45, b[1] + 0.3, "M", fontsize=11, fontweight="bold", color=CLAY)

    def note(x, y, w, h, title, lines, fc):
        ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=fc, ec=NAVY, lw=1.2))
        ax.text(x + 0.15, y + h - 0.22, title, va="top", fontsize=10.5, fontweight="bold")
        ax.text(x + 0.15, y + h - 0.62, "\n".join(lines), va="top", fontsize=9.5,
                family="DejaVu Sans Mono", linespacing=1.35)

    note(0.2, 0.6, 4.6, 2.2, "Subtypes (field stop_type)",
         ["1  Local", "2  Express", "Each subtype can have its own", "default values and domains."], SAND)
    note(5.1, 0.6, 3.5, 2.2, "Range domain",
         ["TripsPerHour", "min 0, max 60", "(field tph)"], WATER)
    note(8.9, 0.6, 3.7, 2.2, "Coded value domain",
         ["ShelterCondition", "G Good    F Fair", "P Poor    N None", "(field condition)"], DOGWOOD)
    ax.text(0.2, 0.15, "PK  primary key    FK  foreign key    ST  subtype field    D  field with a domain",
            fontsize=9.5, color=BASIN)
    ax.set_xlim(0, 13); ax.set_ylim(0, 6.9); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/design-schema.png")


def error_vectors():
    """Same simulated checkpoints as the former data quality chapter (seed 491)."""
    import numpy as np
    rng = np.random.default_rng(491)
    pts = []
    for qx in (0, 2000):
        for qy in (0, 2000):
            pts.append(rng.uniform(250, 1750, size=(5, 2)) + [qx, qy])
    pts = np.vstack(pts)
    err = rng.normal(0, 1.6, size=(20, 2))
    panels = [("Random error", err), ("Bias plus random error", err + [1.41, 1.41])]
    fig, axes = plt.subplots(1, 2, figsize=(10.5, 5.2))
    for ax, (title, e) in zip(axes, panels):
        ax.axhline(2000, color=CORNER, lw=1, ls="--"); ax.axvline(2000, color=CORNER, lw=1, ls="--")
        ax.quiver(pts[:, 0], pts[:, 1], e[:, 0] * 100, e[:, 1] * 100, angles="xy",
                  scale_units="xy", scale=1, color=CLAY, width=0.006, headwidth=4)
        ax.plot(pts[:, 0], pts[:, 1], "o", color=NAVY, ms=6, mec="white", mew=1)
        mx, my = e.mean(axis=0)
        rx, ry = np.sqrt((e ** 2).mean(axis=0))
        rr = np.hypot(rx, ry)
        ax.text(0.02, 0.98, f"mean \u0394x {mx:+.1f} m, mean \u0394y {my:+.1f} m\nRMSE$_r$ {rr:.1f} m",
                transform=ax.transAxes, va="top", fontsize=10,
                bbox=dict(fc="white", ec=CORNER, boxstyle="round,pad=0.3"))
        print(f"{title}: mean dx {mx:+.2f}, mean dy {my:+.2f}, RMSE_r {rr:.2f}")
        ax.set_title(title); ax.set_xlim(-200, 4300); ax.set_ylim(-200, 4500)
        ax.set_aspect("equal"); ax.set_xticks([]); ax.set_yticks([])
    fig.suptitle("Error vectors at 20 checkpoints (arrows 100\u00d7 actual length)", fontsize=12, color=NAVY)
    fig.tight_layout()
    save(fig, f"{OUT}/error-vectors.png")


if __name__ == "__main__":
    gtfs_schema()
    design_schema()
    error_vectors()
