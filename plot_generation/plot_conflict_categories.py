# Figures of the conflict categories A, B, C1 and C2
#
# One figure per category, every figure has two rows:
#   top     - sketches of the general position of the two edges in the
#             critical position (the buffers just touch, the touching place
#             is red) with the dimensions used in the condition
#   bottom  - examples of the category on the test grid, the buffers have
#             the width MARGIN above the critical width W_k, so the overlap
#             (red) is visible; very small overlaps are circled. Only the
#             grid and its close surroundings are shown.
# Edge 1 (blue) points with its end to edge 2 (green).
#
# Categories (d = perpendicular distance, s = shift behind the end of edge 2,
# phi = angle between the edges):
#   A   parallel edges                     W1/2 + W2/2 > d
#   B   end of edge 1 against the side     W2/2 + (W1/2) cos(phi) > d
#   C1  end against end, the flat end of edge 1 lies over edge 2
#                                          W2/2 + (W1/2) cos(phi) > d
#   C2  end against end, the flat end of edge 1 lies beyond the end of edge 2
#                                          W2/2 > d  and  W1/2 > s
#
# The sketches are drawn in real size (1 unit = 1 inch, figures 6 inches
# wide = width of the text in the thesis), so the fonts are printed in the
# size given here.
#
# Reads edges.geojson from the parent folder (run create_grid.py first).
# Saves category_A, category_B, category_C1 and category_C2 (.png, .svg)
# next to this script (folder plot_generation).
# Labels are in Czech because the figures go into the thesis.

import json
import math
import os

import matplotlib.pyplot as plt
from shapely.geometry import LineString

folder = os.path.dirname(os.path.abspath(__file__))  # plot_generation
data_folder = os.path.dirname(folder)                # testovaci_data
S2 = math.sqrt(2)

COLOR_1 = "#1f6fb4"      # edge 1 (blue)
COLOR_2 = "#2a9a3c"      # edge 2 (green)
COLOR_TOUCH = "#d62728"  # touching place / overlap
COLOR_DIM = "#222222"    # dimensions
COLOR_HELP = "#8a8a8a"   # extension lines
COLOR_GRID = "#c8c8c8"   # the test grid

FONT = 9.5               # size of the labels in points
MARGIN = 0.20            # grid examples: buffers this much wider than W_k

PANEL_W = 2.9            # sketch panel in inches (= in data units)
PANEL_H = 2.3
GAP_X = 0.25
TITLE_H = 0.6            # space for the title above a sketch
FIG_W = 2 * PANEL_W + GAP_X

GRID_MAX = 2.4           # the biggest size of one grid example (inches)
GRID_VIEW = (-0.4, 2.4)  # part of the plane shown in the grid examples
GRID_TITLE_H = 0.55
ROW_LABEL_H = 0.3

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["svg.fonttype"] = "none"


# ---------- LOAD THE GRID ----------

with open(os.path.join(data_folder, "edges.geojson"), encoding="utf-8") as f:
    grid_edges = json.load(f)["features"]

grid_line = {}
for edge in grid_edges:
    grid_line[edge["properties"]["edge_id"]] = LineString(edge["geometry"]["coordinates"])


# ---------- FIGURE LAYOUT ----------

def new_figure(grid_count):
    """Figure with two sketches on top and grid_count grid examples below.

    Returns the figure, the list of sketch axes and the list of grid axes.
    """
    size = min(GRID_MAX, (FIG_W - (grid_count - 1) * 0.2) / grid_count)
    bottom_h = ROW_LABEL_H + GRID_TITLE_H + size
    top_h = ROW_LABEL_H + TITLE_H + PANEL_H
    height = top_h + 0.15 + bottom_h
    fig = plt.figure(figsize=(FIG_W, height))

    # row labels
    fig.text(0, 1 - 0.05 / height, "a) obecná poloha hran",
             fontsize=FONT, style="italic", va="top")
    fig.text(0, (bottom_h + 0.0) / height, "b) příklady na testovací mřížce",
             fontsize=FONT, style="italic", va="top")

    sketches = []
    for c in range(2):
        left = c * (PANEL_W + GAP_X) / FIG_W
        bottom = (bottom_h + 0.15) / height
        sketches.append(fig.add_axes([left, bottom, PANEL_W / FIG_W, PANEL_H / height]))

    grids = []
    row_w = grid_count * size + (grid_count - 1) * 0.2
    start = (FIG_W - row_w) / 2
    for c in range(grid_count):
        left = (start + c * (size + 0.2)) / FIG_W
        grids.append(fig.add_axes([left, 0, size / FIG_W, size / height]))
    return fig, sketches, grids


def finish(ax, title, formula, center):
    """Title with the condition and the same scale for every sketch."""
    ax.set_title(title + "\n" + formula, fontsize=FONT + 0.5, linespacing=1.5, pad=6)
    cx, cy = center
    ax.set_xlim(cx - PANEL_W / 2, cx + PANEL_W / 2)
    ax.set_ylim(cy - PANEL_H / 2, cy + PANEL_H / 2)
    ax.set_aspect("equal")
    ax.axis("off")


def save(fig, name):
    fig.savefig(os.path.join(folder, name + ".png"), dpi=600, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(os.path.join(folder, name + ".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("Saved", name)


# ---------- DRAWING HELPERS ----------

def draw_buffer(ax, polygon, color):
    x, y = polygon.exterior.xy
    ax.fill(x, y, facecolor=color, alpha=0.18, edgecolor="none", zorder=1)
    ax.plot(x, y, color=color, linewidth=0.7, alpha=0.8, zorder=2)


def draw_line(ax, start, end, color, width=2.2, marker=5):
    ax.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=width,
            solid_capstyle="butt", zorder=4)
    for p in (start, end):
        ax.plot(p[0], p[1], "o", markersize=marker, markerfacecolor="white",
                markeredgecolor="black", markeredgewidth=1.0, zorder=5)


def draw_edge(ax, start, end, width, color, label):
    """Edge from start (free end) to end with its flat buffer and label.

    The label is written behind the free end of the edge, where the flat
    buffer does not reach.
    """
    draw_buffer(ax, LineString([start, end]).buffer(width / 2, cap_style="flat"), color)
    draw_line(ax, start, end, color)
    length = math.dist(start, end)
    ux = (end[0] - start[0]) / length
    uy = (end[1] - start[1]) / length
    ax.text(start[0] - 0.17 * ux, start[1] - 0.17 * uy, label, color=color,
            fontsize=FONT + 1, fontweight="bold", ha="center", va="center", zorder=9)


def dim(ax, p, q, text, side="right", offset=0.07):
    """Dimension arrow from p to q, label on the given side of its middle."""
    ax.annotate("", xy=q, xytext=p, zorder=6,
                arrowprops=dict(arrowstyle="<|-|>", color=COLOR_DIM, linewidth=0.8,
                                shrinkA=0, shrinkB=0, mutation_scale=8))
    mx = (p[0] + q[0]) / 2
    my = (p[1] + q[1]) / 2
    if side == "right":
        ax.text(mx + offset, my, text, fontsize=FONT, ha="left", va="center", zorder=7)
    elif side == "left":
        ax.text(mx - offset, my, text, fontsize=FONT, ha="right", va="center", zorder=7)
    elif side == "above":
        ax.text(mx, my + offset, text, fontsize=FONT, ha="center", va="bottom", zorder=7)
    elif side == "below":
        ax.text(mx, my - offset, text, fontsize=FONT, ha="center", va="top", zorder=7)
    else:  # side = (x, y) - the label is written exactly there
        ax.text(side[0], side[1], text, fontsize=FONT, ha="left", va="center", zorder=7)


def extension(ax, p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=COLOR_HELP, linewidth=0.6,
            linestyle=(0, (3, 2)), zorder=3)


def projection(ax, corner, foot):
    """Dashed perpendicular from the corner of a flat end to the line of edge 2."""
    ax.plot([corner[0], foot[0]], [corner[1], foot[1]], color=COLOR_DIM, linewidth=0.7,
            linestyle=(0, (2, 2)), zorder=6)
    ax.plot(foot[0], foot[1], "o", markersize=4.5, markerfacecolor="white",
            markeredgecolor=COLOR_DIM, markeredgewidth=0.9, zorder=7)


def touch_point(ax, p):
    ax.plot(p[0], p[1], "o", color=COLOR_TOUCH, markersize=6, zorder=8)


def touch_line(ax, p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=COLOR_TOUCH, linewidth=2.6,
            solid_capstyle="butt", zorder=8)


def fill(ax, polygon, color, alpha, outline):
    """Fill a polygon or every part of a multipolygon."""
    if polygon.geom_type == "Polygon":
        parts = [polygon]
    else:
        parts = list(polygon.geoms)
    for part in parts:
        x, y = part.exterior.xy
        ax.fill(x, y, facecolor=color, alpha=alpha, edgecolor="none", zorder=2)
        ax.plot(x, y, color=color, linewidth=outline, zorder=3)


def czech_number(x):
    return ("%.2f" % x).replace(".", ",")


def grid_example(ax, edge_1, edge_2, critical, critical_text):
    """One pair of grid edges with buffers MARGIN wider than the critical width."""
    width = round(critical + MARGIN, 2)
    for edge_id in grid_line:
        x, y = grid_line[edge_id].xy
        ax.plot(x, y, color=COLOR_GRID, linewidth=0.9, zorder=1)

    buffer_1 = grid_line[edge_1].buffer(width / 2, cap_style="flat")
    buffer_2 = grid_line[edge_2].buffer(width / 2, cap_style="flat")
    fill(ax, buffer_1, COLOR_1, 0.16, 0.5)
    fill(ax, buffer_2, COLOR_2, 0.16, 0.5)
    overlap = buffer_1.intersection(buffer_2)
    fill(ax, overlap, COLOR_TOUCH, 0.85, 0.8)
    # a very small overlap would not be visible - it is circled
    if overlap.area < 0.01:
        p = overlap.centroid
        ax.plot(p.x, p.y, "o", markersize=16, markerfacecolor="none",
                markeredgecolor=COLOR_TOUCH, markeredgewidth=1.2, zorder=6)

    for edge_id, color in [(edge_1, COLOR_1), (edge_2, COLOR_2)]:
        x, y = grid_line[edge_id].xy
        ax.plot(x, y, color=color, linewidth=2.6, solid_capstyle="butt", zorder=4)
    for x in range(3):
        for y in range(3):
            ax.plot(x, y, "o", markersize=4.5, markerfacecolor="white",
                    markeredgecolor="black", markeredgewidth=0.9, zorder=5)

    title = "hrany " + str(edge_1) + " a " + str(edge_2) + "\n"
    title += "$W_k$ = " + critical_text + ", W = " + czech_number(width) + "c"
    ax.set_title(title, fontsize=FONT - 1, linespacing=1.4, pad=3)
    # only the grid and its close surroundings are shown, wide buffers are
    # cut by the frame of the example
    ax.set_aspect("equal")
    ax.set_xlim(GRID_VIEW)
    ax.set_ylim(GRID_VIEW)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color(COLOR_GRID)
        side.set_linewidth(0.6)



# ---------- CATEGORY A: PARALLEL EDGES ----------

def sketch_a_axis(ax):
    w1, w2 = 0.5, 0.7
    p = w1 / 2 + w2 / 2
    draw_edge(ax, (-1.0, -p / 2), (0.6, -p / 2), w1, COLOR_1, "1")
    draw_edge(ax, (-1.0, p / 2), (0.6, p / 2), w2, COLOR_2, "2")
    y_touch = -p / 2 + w1 / 2
    touch_line(ax, (-1.0, y_touch), (0.6, y_touch))
    dim(ax, (-0.55, -p / 2), (-0.55, y_touch), "$W_1/2$")
    dim(ax, (0.05, p / 2), (0.05, y_touch), "$W_2/2$")
    extension(ax, (0.6, p / 2), (1.05, p / 2))
    extension(ax, (0.6, -p / 2), (1.05, -p / 2))
    dim(ax, (0.95, -p / 2), (0.95, p / 2), "$d$")
    finish(ax, "Osové hrany", "$W_1/2 + W_2/2 > d$", (-0.1, 0))


def sketch_a_diagonal(ax):
    w1, w2 = 0.5, 0.7
    p = w1 / 2 + w2 / 2
    d = p * S2
    n = (1 / S2, -1 / S2)        # unit normal from edge 1 to edge 2
    s1, e1 = (-1.0, -0.75), (0.15, 0.4)
    draw_edge(ax, s1, e1, w1, COLOR_1, "1")
    draw_edge(ax, (s1[0] + d, s1[1]), (e1[0] + d, e1[1]), w2, COLOR_2, "2")
    k = w1 / 2
    touch_line(ax, (s1[0] + k * n[0], s1[1] + k * n[1]), (e1[0] + k * n[0], e1[1] + k * n[1]))
    a = (-0.05, 0.2)
    dim(ax, a, (a[0] + p * n[0], a[1] + p * n[1]), "$d$", "right", 0.1)
    finish(ax, "Diagonály", "$W_1/2 + W_2/2 > d$", (0.1, -0.1))


def figure_a():
    fig, sketches, grids = new_figure(4)
    sketch_a_axis(sketches[0])
    sketch_a_diagonal(sketches[1])
    grid_example(grids[0], 0, 2, 1.0, "c")
    grid_example(grids[1], 0, 4, 2.0, "2c")
    grid_example(grids[2], 12, 14, 1 / S2, "0,71c")
    grid_example(grids[3], 14, 16, S2, "1,41c")
    save(fig, "category_A")


# ---------- CATEGORY B: END AGAINST THE SIDE ----------

def sketch_b_perpendicular(ax):
    w1, w2 = 0.5, 0.8
    p = w2 / 2
    draw_edge(ax, (-1.05, 0), (1.05, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0, p + 0.9), (0, p), w1, COLOR_1, "1")
    touch_line(ax, (-w1 / 2, p), (w1 / 2, p))
    dim(ax, (-0.65, 0), (-0.65, p), "$W_2/2$", "left")
    extension(ax, (0, p), (0.7, p))
    dim(ax, (0.6, 0), (0.6, p), "$d$")
    finish(ax, "Kolmo (φ = 90°)", "$W_2/2 > d$", (0, 0.4))


def sketch_b_45(ax):
    w1, w2 = 0.6, 0.6
    a = w1 / (2 * S2)            # how much the corner of the flat end gets closer
    p = w2 / 2 + a
    draw_edge(ax, (-1.05, 0), (1.0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, p + 0.75), (0, p), w1, COLOR_1, "1")
    corner = (a, p - a)
    touch_point(ax, corner)
    extension(ax, (0, p), (-0.5, p))
    dim(ax, (-0.42, 0), (-0.42, p), "$d$", "left")
    extension(ax, corner, (0.6, corner[1]))
    extension(ax, (0, p), (0.6, p))
    dim(ax, (0.52, 0), (0.52, w2 / 2), "$W_2/2$")
    dim(ax, (0.52, w2 / 2), (0.52, p), r"$W_1/(2\sqrt{2})$")
    finish(ax, "Pod úhlem 45°", r"$W_2/2 + W_1/(2\sqrt{2}) > d$", (0.2, 0.55))


def figure_b():
    fig, sketches, grids = new_figure(2)
    sketch_b_perpendicular(sketches[0])
    sketch_b_45(sketches[1])
    grid_example(grids[0], 18, 13, S2, "1,41c")
    grid_example(grids[1], 0, 15, 2 / (S2 + 1), "0,83c")
    save(fig, "category_B")


# ---------- CATEGORY C1: END AGAINST END, TURNED TOWARDS EDGE 2 ----------

def sketch_c1_perpendicular(ax):
    w1, w2 = 0.5, 0.8
    p = w2 / 2
    draw_edge(ax, (-1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0, p + 0.9), (0, p), w1, COLOR_1, "1")
    touch_line(ax, (-w1 / 2, p), (0, p))
    dim(ax, (-0.85, 0), (-0.85, p), "$W_2/2$")
    extension(ax, (0, 0), (0.55, 0))
    extension(ax, (0, p), (0.55, p))
    dim(ax, (0.47, 0), (0.47, p), "$d$")
    finish(ax, "Kolmé hrany (φ = 90°)", "$W_2/2 > d$", (-0.2, 0.45))


def sketch_c1_45(ax):
    w1, w2 = 0.6, 0.6
    a = w1 / (2 * S2)
    p = w2 / 2 + a
    # edge 2 ends in (0, 0) and goes to the right, under the diagonal
    draw_edge(ax, (1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, p + 0.75), (0, p), w1, COLOR_1, "1")
    corner = (a, p - a)
    touch_point(ax, corner)
    extension(ax, (0, p), (-0.5, p))
    extension(ax, (0, 0), (-0.5, 0))
    dim(ax, (-0.42, 0), (-0.42, p), "$d$", "left")
    extension(ax, corner, (0.75, corner[1]))
    extension(ax, (0, p), (0.75, p))
    projection(ax, corner, (corner[0], 0))   # falls on edge 2
    dim(ax, (0.67, 0), (0.67, w2 / 2), "$W_2/2$")
    dim(ax, (0.67, w2 / 2), (0.67, p), r"$W_1/(2\sqrt{2})$")
    finish(ax, "Diagonála (φ = 45°)", r"$W_2/2 + W_1/(2\sqrt{2}) > d$", (0.3, 0.55))


def figure_c1():
    fig, sketches, grids = new_figure(3)
    sketch_c1_perpendicular(sketches[0])
    sketch_c1_45(sketches[1])
    grid_example(grids[0], 9, 0, 2.0, "2c")
    grid_example(grids[1], 16, 0, 4 - 2 * S2, "1,17c")
    grid_example(grids[2], 0, 19, 4 * (S2 - 1), "1,66c")
    save(fig, "category_C1")


# ---------- CATEGORY C2: END AGAINST END, TURNED AWAY ----------

def sketch_c2_shifted(ax):
    w1, w2 = 0.8, 0.7            # vertical edge 1, horizontal edge 2
    s, p = w1 / 2, w2 / 2
    draw_edge(ax, (-1.1, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (s, p + 0.9), (s, p), w1, COLOR_1, "1")
    touch_point(ax, (0, p))
    extension(ax, (0, -w2 / 2), (0, -0.62))
    extension(ax, (s, p), (s, -0.62))
    dim(ax, (0, -0.55), (s, -0.55), "$s$", "below")
    extension(ax, (0, 0), (s + 0.55, 0))
    extension(ax, (s, p), (s + 0.55, p))
    dim(ax, (s + 0.47, 0), (s + 0.47, p), "$d$")
    finish(ax, "Posunuté konce (φ = 90°)", r"$W_2/2 > d \ \wedge\ W_1/2 > s$", (-0.1, 0.35))


def sketch_c2_diagonal(ax):
    w1, w2 = 0.6, 0.8
    p = w2 / 2
    draw_edge(ax, (-1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, p + 0.75), (0, p), w1, COLOR_1, "1")
    touch_point(ax, (0, p))
    dim(ax, (-0.85, 0), (-0.85, p), "$W_2/2$")
    extension(ax, (0, p), (-0.3, p))
    dim(ax, (-0.22, 0), (-0.22, p), "$d$", "right", 0.05)
    # the nearer corner of the flat end lies beyond the end of edge 2
    a = w1 / (2 * S2)
    extension(ax, (0, 0), (0.6, 0))          # line of edge 2 behind its end
    projection(ax, (a, p - a), (a, 0))
    finish(ax, "Diagonála (φ = 45°)", "$W_2/2 > d$", (-0.15, 0.5))


def figure_c2():
    fig, sketches, grids = new_figure(2)
    sketch_c2_shifted(sketches[0])
    sketch_c2_diagonal(sketches[1])
    grid_example(grids[0], 11, 0, 2.0, "2c")
    grid_example(grids[1], 18, 0, 2.0, "2c")
    save(fig, "category_C2")


if __name__ == "__main__":
    figure_a()
    figure_b()
    figure_c1()
    figure_c2()
