# Draw the test grid as two figures for the thesis
#
#   grid_nodes  - grid with node labels only (and x, y axes)
#   grid_edges  - grid with edge ids only (colour by direction)
#
# Reads nodes.geojson and edges.geojson created by create_grid.py from the
# parent folder (testovaci_data), so run create_grid.py first.
# Saves PNG and SVG next to this script (folder plot_generation).
# Labels inside the figures are in Czech because they go into the thesis.

import json
import os

import matplotlib.pyplot as plt


COLORS = {
    "horizontal": "#1f77b4",  # blue
    "vertical": "#2ca02c",    # green
    "diagonal": "#d62728",    # red
}

LEGEND_NAMES = {
    "horizontal": "vodorovné",
    "vertical": "svislé",
    "diagonal": "diagonální",
}


def load_features(file_name):
    """Load a GeoJSON file and return its list of features."""
    with open(file_name, encoding="utf-8") as file:
        return json.load(file)["features"]


def edge_direction(edge):
    """Return 'horizontal', 'vertical' or 'diagonal' for an edge."""
    (x1, y1), (x2, y2) = edge["geometry"]["coordinates"]
    if y1 == y2:
        return "horizontal"
    if x1 == x2:
        return "vertical"
    return "diagonal"


def draw_edges(ax, edges, with_colors):
    """Draw all edges as lines, either coloured by direction or in grey."""
    for edge in edges:
        (x1, y1), (x2, y2) = edge["geometry"]["coordinates"]
        color = COLORS[edge_direction(edge)] if with_colors else "#999999"
        ax.plot([x1, x2], [y1, y2], color=color, linewidth=2, zorder=1)


def draw_nodes(ax, nodes):
    """Draw all nodes as black points."""
    for node in nodes:
        x, y = node["geometry"]["coordinates"]
        ax.plot(x, y, "o", color="black", markersize=8, zorder=3)


def edge_label_position(edge):
    """Return the point where the edge id is written.

    Axis edges get the label in their middle. Both diagonals of a cell
    cross in the middle of the cell, so their labels are moved towards
    the upper end of the diagonal to keep them apart.
    """
    (x1, y1), (x2, y2) = edge["geometry"]["coordinates"]
    x = (x1 + x2) / 2
    y = (y1 + y2) / 2
    if edge_direction(edge) == "diagonal":
        shift = 0.22
        if x2 > x1:   # "/" goes to the right
            x = x + shift
        else:         # "\" goes to the left
            x = x - shift
        y = y + shift
    return x, y


def set_up_axes(ax, show_axes):
    """Common settings of the drawing area."""
    ax.set_aspect("equal")
    ax.set_xlim(-0.4, 2.4)
    ax.set_ylim(-0.4, 2.4)
    if show_axes:
        ax.set_xticks([0, 1, 2])
        ax.set_yticks([0, 1, 2])
        ax.set_xlabel("x")
        ax.set_ylabel("y")
        ax.grid(color="#dddddd", linewidth=0.5)
        ax.set_axisbelow(True)
    else:
        ax.axis("off")


def plot_nodes_figure(nodes, edges, file_name):
    """Figure 1: grid with node labels only."""
    fig, ax = plt.subplots(figsize=(4.5, 4.5))
    draw_edges(ax, edges, with_colors=False)
    draw_nodes(ax, nodes)
    for node in nodes:
        x, y = node["geometry"]["coordinates"]
        ax.annotate(node["properties"]["node_id"], (x, y), xytext=(6, 6),
                    textcoords="offset points", fontsize=10)
    set_up_axes(ax, show_axes=True)
    save_figure(fig, file_name)


def plot_edges_figure(nodes, edges, file_name):
    """Figure 2: grid with edge ids only, coloured by direction."""
    fig, ax = plt.subplots(figsize=(4.5, 4.9))
    draw_edges(ax, edges, with_colors=True)
    draw_nodes(ax, nodes)
    for edge in edges:
        x, y = edge_label_position(edge)
        color = COLORS[edge_direction(edge)]
        ax.text(x, y, str(edge["properties"]["edge_id"]), ha="center", va="center",
                fontsize=10, zorder=4,
                bbox=dict(facecolor="white", edgecolor=color, boxstyle="round,pad=0.2"))
    # legend: one empty line per direction just to get the colour into the legend
    for direction in ["horizontal", "vertical", "diagonal"]:
        ax.plot([], [], color=COLORS[direction], linewidth=2, label=LEGEND_NAMES[direction])
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, 0.02), ncol=3, frameon=False)
    set_up_axes(ax, show_axes=False)
    save_figure(fig, file_name)


def save_figure(fig, file_name):
    """Save the figure as PNG and SVG."""
    fig.savefig(file_name + ".png", dpi=300, bbox_inches="tight")
    fig.savefig(file_name + ".svg", bbox_inches="tight")
    plt.close(fig)


def main():
    folder = os.path.dirname(os.path.abspath(__file__))  # plot_generation
    data_folder = os.path.dirname(folder)                # testovaci_data
    nodes = load_features(os.path.join(data_folder, "nodes.geojson"))
    edges = load_features(os.path.join(data_folder, "edges.geojson"))

    plot_nodes_figure(nodes, edges, os.path.join(folder, "grid_nodes"))
    plot_edges_figure(nodes, edges, os.path.join(folder, "grid_edges"))
    print("Figures saved to", folder)


if __name__ == "__main__":
    main()
