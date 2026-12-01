# Figure for category C2 at 45 degrees: diagonal 18 and the same diagonal
# shifted by one cell to the right
#
# Top row - sketches of the critical position (the buffers just touch,
# the touching place is red):
#   a) diagonal 18 against edge 0 - the end node of the diagonal lies exactly
#      above the end of edge 2 (s = 0), condition W2/2 > d
#   b) the diagonal shifted behind the end of edge 2 by s > 0,
#      condition W2/2 > d + s  and  W1/2 > sqrt(2) * s
# Bottom row - the same two cases on the grid. The test grid 2x2 is widened
# by one column (dashed), because the shifted diagonal [2, 1] - [3, 2] is not
# part of the test grid. The buffers are MARGIN wider than the critical width,
# the small overlap is circled.
#
# Uses the drawing helpers from plot_conflict_categories.py.
# Saves category_C2_shifted (.png, .svg) next to this script.
# Labels are in Czech because the figure goes into the thesis.

import math

import matplotlib.pyplot as plt
from shapely.geometry import LineString

from plot_conflict_categories import (
    COLOR_1, COLOR_2, COLOR_TOUCH, COLOR_GRID, FONT, S2, MARGIN,
    PANEL_W, PANEL_H, GAP_X, TITLE_H, FIG_W, ROW_LABEL_H, GRID_TITLE_H,
    grid_line, draw_edge, dim, extension, projection, touch_point,
    finish, save, fill, czech_number,
)

SHIFTED = LineString([(2, 1), (3, 2)])   # diagonal 18 shifted by one cell
EDGE_0 = grid_line[0]
VIEW_X = (-0.4, 3.4)
VIEW_Y = (-0.9, 2.9)


# ---------- SKETCHES ----------

def sketch_limit(ax):
    """Diagonal 18: end node exactly above the end of edge 2 (s = 0)."""
    w1, w2 = 0.6, 0.9
    d = w2 / 2
    draw_edge(ax, (-1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, d + 0.75), (0, d), w1, COLOR_1, "1")
    touch_point(ax, (0, d))
    dim(ax, (-0.85, 0), (-0.85, d), "$W_2/2$")
    extension(ax, (0, d), (-0.3, d))
    dim(ax, (-0.22, 0), (-0.22, d), "$d$", "right", 0.05)
    # the nearer corner of the flat end lies beyond the end of edge 2
    a = w1 / (2 * S2)
    extension(ax, (0, 0), (0.7, 0))
    projection(ax, (a, d - a), (a, 0))
    finish(ax, "a) diagonála 18, s = 0", "$W_2/2 > d$", (-0.1, 0.5))


def sketch_shifted(ax):
    """Diagonal shifted behind the end of edge 2 by s."""
    d, s = 0.45, 0.35
    w2 = 2 * (d + s)             # critical width of edge 2
    w1 = 1.3                     # wide enough: W1/2 > sqrt(2) * s
    end = (s, d)
    draw_edge(ax, (-1.1, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (s + 0.75, d + 0.75), end, w1, COLOR_1, "1")
    # the corner of buffer 2 touches the flat end of buffer 1
    touch = (0, d + s)
    touch_point(ax, touch)
    # d and s
    extension(ax, (0, 0), (s + 0.5, 0))
    extension(ax, end, (s + 0.5, d))
    dim(ax, (s + 0.42, 0), (s + 0.42, d), "$d$")
    dim(ax, (0, d), (s, d), "$s$", "below", 0.05)
    # W2/2 = d + s
    dim(ax, (-0.75, 0), (-0.75, w2 / 2), "$W_2/2$", "left")
    # part of the flat end of buffer 1 from its end node to the touching place
    o = 0.1
    a = (end[0] + o / S2, end[1] + o / S2)
    b = (touch[0] + o / S2, touch[1] + o / S2)
    dim(ax, a, b, r"$\sqrt{2}\,s$", ((a[0] + b[0]) / 2 + 0.08, (a[1] + b[1]) / 2 + 0.1))
    finish(ax, "b) posunutá diagonála, s > 0",
           r"$W_2/2 > d + s \ \wedge\ W_1/2 > \sqrt{2}\,s$", (0.1, 0.35))


# ---------- GRID EXAMPLES ----------

def grid_example(ax, diagonal, critical, title):
    width = round(critical + MARGIN, 2)
    # test grid 2x2
    for edge_id in grid_line:
        x, y = grid_line[edge_id].xy
        ax.plot(x, y, color=COLOR_GRID, linewidth=0.9, zorder=1)
    # extra column, not part of the test grid
    extra = [((2, 0), (3, 0)), ((2, 1), (3, 1)), ((2, 2), (3, 2)),
             ((3, 0), (3, 1)), ((3, 1), (3, 2))]
    for p, q in extra:
        ax.plot([p[0], q[0]], [p[1], q[1]], color=COLOR_GRID, linewidth=0.9,
                linestyle=(0, (3, 2)), zorder=1)

    buffer_1 = diagonal.buffer(width / 2, cap_style="flat")
    buffer_2 = EDGE_0.buffer(width / 2, cap_style="flat")
    fill(ax, buffer_1, COLOR_1, 0.16, 0.5)
    fill(ax, buffer_2, COLOR_2, 0.16, 0.5)
    overlap = buffer_1.intersection(buffer_2)
    fill(ax, overlap, COLOR_TOUCH, 0.85, 0.8)
    p = overlap.centroid
    ax.plot(p.x, p.y, "o", markersize=16, markerfacecolor="none",
            markeredgecolor=COLOR_TOUCH, markeredgewidth=1.2, zorder=6)

    for line, color in [(diagonal, COLOR_1), (EDGE_0, COLOR_2)]:
        x, y = line.xy
        ax.plot(x, y, color=color, linewidth=2.6, solid_capstyle="butt", zorder=4)
    for x in range(4):
        for y in range(3):
            ax.plot(x, y, "o", markersize=4.5, markerfacecolor="white",
                    markeredgecolor="black", markeredgewidth=0.9, zorder=5)

    title += "\n$W_k$ = " + czech_number(critical).replace(",00", "") + "c, W = " + czech_number(width) + "c"
    ax.set_title(title, fontsize=FONT - 1, linespacing=1.4, pad=3)
    ax.set_aspect("equal")
    ax.set_xlim(VIEW_X)
    ax.set_ylim(VIEW_Y)
    ax.set_xticks([])
    ax.set_yticks([])
    for side in ax.spines.values():
        side.set_color(COLOR_GRID)
        side.set_linewidth(0.6)


# ---------- FIGURE ----------

def figure_c2_shifted():
    size = (FIG_W - 0.2) / 2
    bottom_h = ROW_LABEL_H + GRID_TITLE_H + size
    top_h = ROW_LABEL_H + TITLE_H + PANEL_H
    height = top_h + 0.15 + bottom_h
    fig = plt.figure(figsize=(FIG_W, height))
    fig.text(0, 1 - 0.05 / height, "obecná poloha hran",
             fontsize=FONT, style="italic", va="top")
    fig.text(0, bottom_h / height, "na mřížce (čárkovaně sloupec mimo testovací mřížku)",
             fontsize=FONT, style="italic", va="top")

    sketches = []
    for c in range(2):
        left = c * (PANEL_W + GAP_X) / FIG_W
        sketches.append(fig.add_axes([left, (bottom_h + 0.15) / height,
                                      PANEL_W / FIG_W, PANEL_H / height]))
    grids = []
    for c in range(2):
        left = c * (size + 0.2) / FIG_W
        grids.append(fig.add_axes([left, 0, size / FIG_W, size / height]))

    sketch_limit(sketches[0])
    sketch_shifted(sketches[1])
    grid_example(grids[0], grid_line[18], 2.0, "hrany 18 a 0")
    grid_example(grids[1], SHIFTED, 4.0, "hrana 18 posunutá o 1 doprava a hrana 0")
    save(fig, "category_C2_shifted")


if __name__ == "__main__":
    # check of the critical widths: no overlap just below, overlap just above
    for line, critical in [(grid_line[18], 2.0), (SHIFTED, 4.0)]:
        for w in (critical - 0.01, critical + 0.01):
            area = line.buffer(w / 2, cap_style="flat").intersection(
                EDGE_0.buffer(w / 2, cap_style="flat")).area
            print("W =", w, "overlap", round(area, 6))
    figure_c2_shifted()
