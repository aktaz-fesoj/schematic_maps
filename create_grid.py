# The grid has 2 x 2 cells, so the nodes are at points [0,0] to [2,2].
# Coordinates are just pseudo-coordinates (origin is bottom left),
# the unit is the distance between two grid nodes.
# Every node is connected to all its neighbours, also diagonally.
#
# Edge numbering:
#   0-5    horizontal - row by row from the bottom, left to right
#   6-11   vertical   - column by column from the left, bottom to top
#   12-19  diagonal   - cell by cell (bottom left, bottom right, top left,
#                       top right), in each cell first "/" and then "\"
#
# Output: nodes.geojson and edges.geojson in the same folder as this script

import json
import os

n = 2  # number of cells in one direction

folder = os.path.dirname(os.path.abspath(__file__))


# ---------- NODES ----------

nodes = []
for y in range(n + 1):
    for x in range(n + 1):
        # node id is made from the coordinates, e.g. n1_2
        node = {
            "type": "Feature",
            "properties": {"node_id": "n" + str(x) + "_" + str(y)},
            "geometry": {"type": "Point", "coordinates": [x, y]},
        }
        nodes.append(node)


# ---------- EDGES ----------

# first only the start and end points of all edges [x1, y1, x2, y2] are collected,
# the order in this list gives the edge id
lines = []

# horizontal
for y in range(n + 1):
    for x in range(n):
        lines.append([x, y, x + 1, y])

# vertical
for x in range(n + 1):
    for y in range(n):
        lines.append([x, y, x, y + 1])

# diagonal
for y in range(n):
    for x in range(n):
        lines.append([x, y, x + 1, y + 1])  # "/"
        lines.append([x + 1, y, x, y + 1])  # "\"

# now make geojson features from the list
edges = []
for i in range(len(lines)):
    x1 = lines[i][0]
    y1 = lines[i][1]
    x2 = lines[i][2]
    y2 = lines[i][3]

    edge = {
        "type": "Feature",
        "properties": {
            "edge_id": i,
            "from_node": "n" + str(x1) + "_" + str(y1),
            "to_node": "n" + str(x2) + "_" + str(y2),
        },
        "geometry": {"type": "LineString", "coordinates": [[x1, y1], [x2, y2]]},
    }
    edges.append(edge)


# ---------- SAVE ----------

nodes_geojson = {"type": "FeatureCollection", "features": nodes}
with open(os.path.join(folder, "nodes.geojson"), "w", encoding="utf-8") as f:
    json.dump(nodes_geojson, f, ensure_ascii=False, indent=2)

edges_geojson = {"type": "FeatureCollection", "features": edges}
with open(os.path.join(folder, "edges.geojson"), "w", encoding="utf-8") as f:
    json.dump(edges_geojson, f, ensure_ascii=False, indent=2)

# check - should be 9 nodes and 20 edges
print("Nodes:", len(nodes))
print("Edges:", len(edges))
