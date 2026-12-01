# Overview figure of all conflict types on the test grid
#
# For every conflict type (and distance d) one example pair of edges is
# drawn with buffers of the width used in the step-by-step check, i.e.
# 0.10 above the predicted critical width of the type. The grid is grey,
# the two edges and their buffers are in colour and the overlap of the
# buffers (= the conflict) is red.
#
# Reads edges.geojson from the parent folder (run create_grid.py first).
# Saves conflict_types.png and conflict_types.svg next to this script
# (folder plot_generation).
# Labels inside the figure are in Czech because it goes into the thesis.

import json
import math
import os

import matplotlib.pyplot as plt
from shapely.geometry import LineString

folder = os.path.dirname(os.path.abspath(__file__))  # plot_generation
data_folder = os.path.dirname(folder)                # testovaci_data
S2 = math.sqrt(2)
K = 0.5 + 1 / (2 * S2)

# type, distance d (in c), predicted critical width, example pair (edge 1, edge 2)
EXAMPLES = [
    ["B", "c", 1 / S2, 12, 14],
    ["C4", "c", (1 / S2) / K, 0, 15],
    ["A", "c", 1.0, 0, 2],
    ["C3", "c", 1 / K, 16, 0],
    ["C2", "c", S2, 18, 13],
    ["B", "2c", S2, 14, 16],
    ["C4", "2c", (2 / S2) / K, 0, 19],
    ["A", "2c", 2.0, 0, 4],
    ["D1", "c", 2.0, 9, 0],
    ["D2", "c", 2.0, 18, 0],
]

COLOR_1 = "#1f6fb4"
COLOR_2 = "#2a9a3c"
COLOR_CONFLICT = "#d62728"

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["svg.fonttype"] = "none"


# ---------- LOAD EDGES ----------

with open(os.path.join(data_folder, "edges.geojson"), encoding="utf-8") as f:
    edges = json.load(f)["features"]

line = {}
for edge in edges:
    line[edge["properties"]["edge_id"]] = LineString(edge["geometry"]["coordinates"])


# ---------- DRAWING ----------

def czech_number(x):
    return ("%.2f" % x).replace(".", ",")


def fill(ax, polygon, color, alpha, outline):
    if polygon.geom_type == "Polygon":
        parts = [polygon]
    else:
        parts = list(polygon.geoms)
    for part in parts:
        x, y = part.exterior.xy
        ax.fill(x, y, facecolor=color, alpha=alpha, edgecolor="none", zorder=2)
        ax.plot(x, y, color=color, linewidth=outline, zorder=3)


def draw_panel(ax, conflict_type, d, critical, a, b):
    width = round(critical + 0.10, 2)

    # whole grid in light grey
    for edge_id in line:
        x, y = line[edge_id].xy
        ax.plot(x, y, color="#c8c8c8", linewidth=0.8, zorder=1)

    buffer_a = line[a].buffer(width / 2, cap_style="flat")
    buffer_b = line[b].buffer(width / 2, cap_style="flat")
    fill(ax, buffer_a, COLOR_1, 0.16, 0.5)
    fill(ax, buffer_b, COLOR_2, 0.16, 0.5)
    overlap = buffer_a.intersection(buffer_b)
    fill(ax, overlap, COLOR_CONFLICT, 0.85, 0.8)
    # a very small overlap would not be visible - it is circled
    if overlap.area < 0.01:
        p = overlap.centroid
        ax.plot(p.x, p.y, "o", markersize=13, markerfacecolor="none",
                markeredgecolor=COLOR_CONFLICT, markeredgewidth=1.3, zorder=6)

    for edge_id, color in [(a, COLOR_1), (b, COLOR_2)]:
        x, y = line[edge_id].xy
        ax.plot(x, y, color=color, linewidth=2.2, solid_capstyle="butt", zorder=4)

    for x in range(3):
        for y in range(3):
            ax.plot(x, y, "o", markersize=3.2, markerfacecolor="white",
                    markeredgecolor="black", markeredgewidth=0.8, zorder=5)

    title = conflict_type + ", d = " + d + "\nhrany " + str(a) + " a " + str(b) + "\nW = " + czech_number(width) + "c"
    ax.set_title(title, fontsize=8, linespacing=1.3, pad=3)
    ax.set_aspect("equal")
    ax.set_xlim(-1.1, 3.1)
    ax.set_ylim(-1.1, 3.1)
    ax.axis("off")


fig, axes = plt.subplots(2, 5, figsize=(6.3, 3.9))
for example, ax in zip(EXAMPLES, axes.flatten()):
    draw_panel(ax, example[0], example[1], example[2], example[3], example[4])

fig.subplots_adjust(left=0, right=1, bottom=0, top=0.86, wspace=0.08, hspace=0.45)
fig.savefig(os.path.join(folder, "conflict_types.png"), dpi=600, bbox_inches="tight", pad_inches=0.03)
fig.savefig(os.path.join(folder, "conflict_types.svg"), bbox_inches="tight", pad_inches=0.03)
print("Saved conflict_types.png and .svg")
