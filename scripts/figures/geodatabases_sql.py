"""Diagrams for Chapter 7, Geodatabases and Spatial SQL
(images/geodatabases-sql/).

Run from the repository root:  python3 scripts/figures/geodatabases_sql.py
Needs matplotlib only.
"""
import os, sys
sys.path.insert(0, os.path.dirname(__file__))
from style import *  # noqa
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch, Circle, Polygon
from matplotlib.path import Path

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


def areal_weighting():
    fig, ax = plt.subplots(figsize=(10, 6.2))
    # two block groups
    A = Rectangle((0, 1.6), 4, 4, fc=FOG, ec=NAVY, lw=2)
    B = Rectangle((4, 1.6), 3, 4, fc=FOG, ec=NAVY, lw=2)
    ax.add_patch(A); ax.add_patch(B)
    # walk zone drawn with straight edges so the shares are exact as labeled
    # A: area 16; inside 4 -> 25%. B: area 12; inside 7.2 -> 60%.
    ax.add_patch(Rectangle((2, 3.6), 2, 2, fc=BLUE, alpha=0.35, ec="none"))      # 4 in A
    ax.add_patch(Rectangle((4, 1.6 + 1.6), 3, 2.4, fc=BLUE, alpha=0.35, ec="none"))  # 7.2 in B
    zone = Polygon([(2, 3.6), (4, 3.6), (4, 3.2), (7, 3.2), (7, 5.6), (2, 5.6)], closed=True,
                   fc="none", ec=PINE, lw=3, ls="--")
    ax.add_patch(zone)
    ax.text(1.0, 2.2, "Block group A\n400 households", fontsize=11.5, fontweight="bold")
    ax.text(4.25, 2.2, "Block group B\n300 households", fontsize=11.5, fontweight="bold")
    ax.text(3.0, 4.6, "25% of A\n0.25 × 400\n= 100", ha="center", va="center", fontsize=10.5)
    ax.text(5.5, 4.4, "60% of B\n0.60 × 300\n= 180", ha="center", va="center", fontsize=10.5)
    ax.text(7.25, 5.35, "Walk zone\n(400 m of a\nfrequent stop)", fontsize=10.5, color=PINE, va="top",
            fontweight="bold")
    ax.add_patch(FancyBboxPatch((0.6, 0.1), 5.8, 0.9, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=SAND, ec=NAVY, lw=1.3))
    ax.text(3.5, 0.55, "Estimate for the zone: 100 + 180 = 280 households", ha="center", va="center",
            fontsize=12, fontweight="bold")
    ax.set_xlim(-0.2, 9.4); ax.set_ylim(0, 5.9); ax.set_aspect("equal"); ax.axis("off")
    save(fig, f"{OUT}/areal-weighting.png")


if __name__ == "__main__":
    gtfs_schema()
    areal_weighting()
