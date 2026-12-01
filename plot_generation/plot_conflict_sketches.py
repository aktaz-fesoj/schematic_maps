# Sketches of the conflict types A, B, C1-C4, D1, D2
#
# Every panel shows two edges in the critical position - their buffers
# just touch (the touching place is red). The dimensions show where the
# condition of the type comes from (d, W1/2, W2/2, W1/(2*sqrt(2)) ...).
# Edge 1 (blue) points with its end to edge 2 (green).
#
# All panels have the same size and the same scale (1 unit = 1 inch),
# and the figures are 6.3 inches wide, which is the width of the text in
# the thesis - so the fonts are printed in the size given here.
#
# Saves sketches_AB, sketches_C and sketches_D (.png and .svg) next to
# this script (folder plot_generation). Needs no input data. Labels are in Czech because they go into the thesis.

import math
import os

import matplotlib.pyplot as plt
from shapely.geometry import LineString
from shapely.ops import unary_union

folder = os.path.dirname(os.path.abspath(__file__))
S2 = math.sqrt(2)

COLOR_1 = "#1f6fb4"      # edge 1 (blue)
COLOR_2 = "#2a9a3c"      # edge 2 (green)
COLOR_TOUCH = "#d62728"  # place where the buffers touch
COLOR_DIM = "#222222"    # dimensions
COLOR_HELP = "#8a8a8a"   # extension lines

FONT = 9.5               # size of the labels in points

PANEL_W = 2.9            # size of one panel in inches (= in data units)
PANEL_H = 2.3
GAP_X = 0.25
TITLE_H = 0.55           # space for the title above every panel

plt.rcParams["font.family"] = "DejaVu Sans"
plt.rcParams["mathtext.fontset"] = "dejavusans"
plt.rcParams["svg.fonttype"] = "none"


# ---------- FIGURE AND PANELS ----------

def new_figure(rows, cols):
    """Figure with rows x cols panels of the same size, returns the axes."""
    width = cols * PANEL_W + (cols - 1) * GAP_X
    height = rows * (PANEL_H + TITLE_H)
    fig = plt.figure(figsize=(width, height))
    axes = []
    for r in range(rows):
        for c in range(cols):
            left = c * (PANEL_W + GAP_X) / width
            bottom = (rows - 1 - r) * (PANEL_H + TITLE_H) / height
            ax = fig.add_axes([left, bottom, PANEL_W / width, PANEL_H / height])
            axes.append(ax)
    return fig, axes


def finish(ax, title, formula, center):
    """Title with the condition and the same scale for every panel."""
    ax.set_title(title + "\n" + formula, fontsize=FONT + 0.5, linespacing=1.5, pad=6)
    cx, cy = center
    ax.set_xlim(cx - PANEL_W / 2, cx + PANEL_W / 2)
    ax.set_ylim(cy - PANEL_H / 2, cy + PANEL_H / 2)
    ax.set_aspect("equal")
    ax.axis("off")


# ---------- DRAWING HELPERS ----------

def draw_buffer(ax, polygon, color):
    x, y = polygon.exterior.xy
    ax.fill(x, y, facecolor=color, alpha=0.18, edgecolor="none", zorder=1)
    ax.plot(x, y, color=color, linewidth=0.7, alpha=0.8, zorder=2)


def draw_edge(ax, start, end, width, color, label):
    """Edge from start (free end) to end, its flat buffer and the label.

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


def draw_line(ax, start, end, color):
    ax.plot([start[0], end[0]], [start[1], end[1]], color=color, linewidth=2.2,
            solid_capstyle="butt", zorder=4)
    for p in (start, end):
        ax.plot(p[0], p[1], "o", markersize=5, markerfacecolor="white",
                markeredgecolor="black", markeredgewidth=1.1, zorder=5)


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


def touch_point(ax, p):
    ax.plot(p[0], p[1], "o", color=COLOR_TOUCH, markersize=6, zorder=8)


def touch_line(ax, p, q):
    ax.plot([p[0], q[0]], [p[1], q[1]], color=COLOR_TOUCH, linewidth=2.6,
            solid_capstyle="butt", zorder=8)


# ---------- TYPE A ----------

def panel_a(ax):
    w1, w2 = 0.5, 0.7
    d = w1 / 2 + w2 / 2
    draw_edge(ax, (-1.0, -d / 2), (0.6, -d / 2), w1, COLOR_1, "1")
    draw_edge(ax, (-1.0, d / 2), (0.6, d / 2), w2, COLOR_2, "2")
    y_touch = -d / 2 + w1 / 2
    touch_line(ax, (-1.0, y_touch), (0.6, y_touch))
    dim(ax, (-0.55, -d / 2), (-0.55, y_touch), "$W_1/2$")
    dim(ax, (0.05, d / 2), (0.05, y_touch), "$W_2/2$")
    extension(ax, (0.6, d / 2), (1.05, d / 2))
    extension(ax, (0.6, -d / 2), (1.05, -d / 2))
    dim(ax, (0.95, -d / 2), (0.95, d / 2), "$d$")
    finish(ax, "A – rovnoběžné osové hrany", "$W_1/2 + W_2/2 > d$", (-0.1, 0))


# ---------- TYPE B ----------

def panel_b(ax):
    w1, w2 = 0.5, 0.7
    p = w1 / 2 + w2 / 2          # perpendicular distance
    d = p * S2                   # distance along the x axis
    n = (1 / S2, -1 / S2)        # unit normal from edge 1 to edge 2
    s1, e1 = (-1.0, -0.75), (0.15, 0.4)
    draw_edge(ax, s1, e1, w1, COLOR_1, "1")
    draw_edge(ax, (s1[0] + d, s1[1]), (e1[0] + d, e1[1]), w2, COLOR_2, "2")
    k = w1 / 2
    touch_line(ax, (s1[0] + k * n[0], s1[1] + k * n[1]), (e1[0] + k * n[0], e1[1] + k * n[1]))
    # d along the x axis (edge 1 is the line y = x + 0.25)
    y = -0.45
    dim(ax, (y - 0.25, y), (y - 0.25 + d, y), "$d$", "below")
    # perpendicular distance d / sqrt(2)
    a = (-0.05, 0.2)
    dim(ax, a, (a[0] + p * n[0], a[1] + p * n[1]), r"$d/\sqrt{2}$", "right", 0.13)
    finish(ax, "B – rovnoběžné diagonály", r"$W_1/2 + W_2/2 > d/\sqrt{2}$", (0.1, -0.1))


# ---------- TYPE C ----------

def panel_c1(ax):
    w1, w2 = 0.5, 0.8
    d = w2 / 2
    draw_edge(ax, (-1.05, 0), (1.05, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0, d + 0.9), (0, d), w1, COLOR_1, "1")
    touch_line(ax, (-w1 / 2, d), (w1 / 2, d))
    dim(ax, (-0.65, 0), (-0.65, d), "$W_2/2$", "left")
    extension(ax, (0, d), (0.7, d))
    dim(ax, (0.6, 0), (0.6, d), "$d$")
    finish(ax, "C1 – osová hrana kolmo k osové", "$W_2/2 > d$", (0, 0.4))


def panel_c2(ax):
    w1, w2 = 0.5, 1.0
    p = w2 / 2                   # perpendicular distance of the end node
    d = p * S2
    draw_edge(ax, (-0.55, 0.55), (0.55, -0.55), w2, COLOR_2, "2")
    e = (p / S2, p / S2)         # end node of edge 1
    draw_edge(ax, (e[0] + 0.65, e[1] + 0.65), e, w1, COLOR_1, "1")
    c = w1 / 2 / S2
    touch_line(ax, (e[0] - c, e[1] + c), (e[0] + c, e[1] - c))
    dim(ax, (0, 0), e, r"$d/\sqrt{2}$", (0.3, -0.05))
    dim(ax, (e[0] - d, e[1]), e, "$d$", "above")
    finish(ax, "C2 – diagonála kolmo k diagonále", r"$W_2/2 > d/\sqrt{2}$", (0.25, 0.13))


def panel_c3(ax):
    w1, w2 = 0.6, 0.6
    a = w1 / (2 * S2)            # how much the corner of the flat end gets closer
    d = w2 / 2 + a
    draw_edge(ax, (-1.05, 0), (1.0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, d + 0.75), (0, d), w1, COLOR_1, "1")
    corner = (a, d - a)
    touch_point(ax, corner)
    extension(ax, (0, d), (-0.5, d))
    dim(ax, (-0.42, 0), (-0.42, d), "$d$", "left")
    extension(ax, corner, (0.6, corner[1]))
    extension(ax, (0, d), (0.6, d))
    dim(ax, (0.52, 0), (0.52, w2 / 2), "$W_2/2$")
    dim(ax, (0.52, w2 / 2), (0.52, d), r"$W_1/(2\sqrt{2})$")
    finish(ax, "C3 – diagonála k osové hraně", r"$W_2/2 + W_1/(2\sqrt{2}) > d$", (0.2, 0.55))


def panel_c4(ax):
    w1, w2 = 0.6, 0.6
    a = w1 / (2 * S2)
    p = w2 / 2 + a               # perpendicular distance of the end node
    d = p * S2
    # edge 1 horizontal ending in (0, 0), edge 2 on the line x + y = d
    draw_edge(ax, (-1.05, 0), (0, 0), w1, COLOR_1, "1")
    draw_edge(ax, (d + 0.7, -0.7), (d - 0.7, 0.7), w2, COLOR_2, "2")
    touch_point(ax, (0, w1 / 2))
    extension(ax, (0, -w1 / 2), (0, -0.62))
    extension(ax, (d, 0), (d, -0.62))
    dim(ax, (0, -0.55), (d, -0.55), "$d$", "below")
    dim(ax, (0, 0), (d / 2, d / 2), r"$d/\sqrt{2}$", "right", 0.13)
    finish(ax, "C4 – osová hrana k diagonále", r"$W_2/2 + W_1/(2\sqrt{2}) > d/\sqrt{2}$", (0.2, -0.05))


# ---------- TYPE D ----------

def panel_d1(ax):
    w1, w2 = 0.5, 0.8
    d = w2 / 2
    draw_edge(ax, (-1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0, d + 0.9), (0, d), w1, COLOR_1, "1")
    touch_line(ax, (-w1 / 2, d), (0, d))
    dim(ax, (-0.85, 0), (-0.85, d), "$W_2/2$")
    extension(ax, (0, 0), (0.55, 0))
    extension(ax, (0, d), (0.55, d))
    dim(ax, (0.47, 0), (0.47, d), "$d$")
    finish(ax, "D1 – konce kolmých osových hran", "$W_2/2 > d$", (-0.2, 0.45))


def panel_d1_shifted(ax):
    ws, wv = 0.8, 0.7            # vertical (s) and horizontal (v) edge
    dx, dy = ws / 2, wv / 2
    draw_edge(ax, (-1.1, 0), (0, 0), wv, COLOR_2, "v")
    draw_edge(ax, (dx, dy + 0.9), (dx, dy), ws, COLOR_1, "s")
    touch_point(ax, (0, dy))
    extension(ax, (0, -wv / 2), (0, -0.62))
    extension(ax, (dx, dy), (dx, -0.62))
    dim(ax, (0, -0.55), (dx, -0.55), "$d_x$", "below")
    extension(ax, (0, 0), (dx + 0.55, 0))
    extension(ax, (dx, dy), (dx + 0.55, dy))
    dim(ax, (dx + 0.47, 0), (dx + 0.47, dy), "$d_y$")
    finish(ax, "D1 – posunuté konce", r"$W_s/2 > d_x \ \wedge\ W_v/2 > d_y$", (-0.1, 0.35))


def panel_d2(ax):
    w1, w2 = 0.6, 0.8
    d = w2 / 2
    draw_edge(ax, (-1.2, 0), (0, 0), w2, COLOR_2, "2")
    draw_edge(ax, (0.75, d + 0.75), (0, d), w1, COLOR_1, "1")
    touch_point(ax, (0, d))
    dim(ax, (-0.85, 0), (-0.85, d), "$W_2/2$")
    extension(ax, (0, d), (-0.3, d))
    dim(ax, (-0.22, 0), (-0.22, d), "$d$", "right", 0.05)
    finish(ax, "D2 – osová hrana a odvrácená diagonála", "$W_2/2 > d$", (-0.15, 0.5))


def panel_t_junction(ax):
    # edges 0 and 1 of the grid meet in a node, edge 9 points to that node
    w9, w01 = 0.5, 0.8
    d = w01 / 2
    both = unary_union([LineString([(-1.1, 0), (0, 0)]).buffer(w01 / 2, cap_style="flat"),
                        LineString([(0, 0), (1.1, 0)]).buffer(w01 / 2, cap_style="flat")])
    draw_buffer(ax, both, COLOR_2)
    draw_line(ax, (-1.1, 0), (0, 0), COLOR_2)
    draw_line(ax, (0, 0), (1.1, 0), COLOR_2)
    ax.text(-1.27, 0, "0", color=COLOR_2, fontsize=FONT + 1, fontweight="bold", ha="center", va="center")
    ax.text(1.27, 0, "1", color=COLOR_2, fontsize=FONT + 1, fontweight="bold", ha="center", va="center")
    draw_edge(ax, (0, d + 0.9), (0, d), w9, COLOR_1, "9")
    touch_line(ax, (-w9 / 2, d), (w9 / 2, d))
    extension(ax, (0, d), (0.75, d))
    dim(ax, (0.65, 0), (0.65, d), "$d$")
    finish(ax, "T-styk (C1) = dvě dvojice D1", "$W_2/2 > d$", (0, 0.45))


# ---------- FIGURES ----------

def save(fig, name):
    fig.savefig(os.path.join(folder, name + ".png"), dpi=600, bbox_inches="tight", pad_inches=0.03)
    fig.savefig(os.path.join(folder, name + ".svg"), bbox_inches="tight", pad_inches=0.03)
    plt.close(fig)
    print("Saved", name)


fig, axes = new_figure(1, 2)
panel_a(axes[0])
panel_b(axes[1])
save(fig, "sketches_AB")

fig, axes = new_figure(2, 2)
panel_c1(axes[0])
panel_c2(axes[1])
panel_c3(axes[2])
panel_c4(axes[3])
save(fig, "sketches_C")

fig, axes = new_figure(2, 2)
panel_d1(axes[0])
panel_d1_shifted(axes[1])
panel_d2(axes[2])
panel_t_junction(axes[3])
save(fig, "sketches_D")
