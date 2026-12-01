# Figure for category C2 with perpendicular edges (shifted ends)
#
# One row: a) sketch of the critical position (the buffers just touch,
# the touching place is red), b) example on the test grid - edges 11 and 0,
# buffers MARGIN (0.20) wider than the critical width, the small overlap is circled.
#
# Uses the drawing helpers from plot_conflict_categories.py.
# Saves category_C2_perpendicular (.png, .svg) next to this script.
# Labels are in Czech because the figure goes into the thesis.

import matplotlib.pyplot as plt

from plot_conflict_categories import (
    FONT, PANEL_W, PANEL_H, GAP_X, TITLE_H, FIG_W, ROW_LABEL_H,
    GRID_MAX, GRID_TITLE_H, sketch_c2_shifted, grid_example, save,
)


def figure_c2_perpendicular():
    size = GRID_MAX
    height = ROW_LABEL_H + TITLE_H + PANEL_H
    fig = plt.figure(figsize=(FIG_W, height))
    fig.text(0, 1 - 0.05 / height, "a) obecná poloha hran",
             fontsize=FONT, style="italic", va="top")
    fig.text((PANEL_W + GAP_X) / FIG_W, 1 - 0.05 / height, "b) příklad na testovací mřížce",
             fontsize=FONT, style="italic", va="top")
    sketch = fig.add_axes([0, 0, PANEL_W / FIG_W, PANEL_H / height])
    left = (PANEL_W + GAP_X + (FIG_W - PANEL_W - GAP_X - size) / 2) / FIG_W
    grid = fig.add_axes([left, 0, size / FIG_W, size / height])
    sketch_c2_shifted(sketch)
    grid_example(grid, 11, 0, 2.0, "2c")
    save(fig, "category_C2_perpendicular")


if __name__ == "__main__":
    figure_c2_perpendicular()
