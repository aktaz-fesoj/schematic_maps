# Database of all combinations of switched-on edges
#
# Reads edges.geojson (made by create_grid.py) and writes combinations.csv
# with one row for every combination of edges that are switched on.
# Combinations where both diagonals of one cell are on (they cross in the
# middle of the cell, where there is no node) are left out - that case is
# handled separately.
#
# Columns:
#   combination_id  1, 2, 3, ...
#   e0 ... e19      1 = edge switched on, 0 = switched off
#   edges           ids of switched-on edges as text, e.g. "0,3,12"
#   connected       1 = the switched-on edges form one connected network,
#                   0 = the network falls apart into more pieces
#
# Output: combinations.csv in the same folder as this script

import csv
import json
import os

folder = os.path.dirname(os.path.abspath(__file__))


# ---------- LOAD EDGES ----------

with open(os.path.join(folder, "edges.geojson"), encoding="utf-8") as f:
    data = json.load(f)

edges = data["features"]
edge_count = len(edges)  # 20

# the two nodes of every edge are saved by edge id,
# so the geojson does not have to be searched all the time
from_node = {}
to_node = {}
for edge in edges:
    edge_id = edge["properties"]["edge_id"]
    from_node[edge_id] = edge["properties"]["from_node"]
    to_node[edge_id] = edge["properties"]["to_node"]


# ---------- CROSSING DIAGONALS ----------

crossing_pairs = [[12, 13], [14, 15], [16, 17], [18, 19]]


# ---------- ALL COMBINATIONS ----------

# Every combination is represented by one whole number from 1 to 2^20 - 1
# written in binary: the i-th binary digit indicates whether edge i is switched on.
# E.g. number 5 = binary 101 -> edges 0 and 2 are switched on.
# So when all the numbers are iterated, all the combinations are covered.

header = ["combination_id"]
for i in range(edge_count):
    header.append("e" + str(i))
header.append("edges")
header.append("connected")

combination_id = 0
connected_count = 0

f = open(os.path.join(folder, "combinations.csv"), "w", newline="", encoding="utf-8")
writer = csv.writer(f)
writer.writerow(header)

for number in range(1, 2 ** edge_count):

    # convert the number to binary -> 1 / 0 for every edge
    # format() gives e.g. "101" for 5, zfill adds zeros to the front
    # so that there is one digit for every edge
    binary = format(number, "b").zfill(edge_count)

    # the last digit belongs to edge 0, so the text is read backwards
    switched = []
    for digit in reversed(binary):
        switched.append(int(digit))

    # leave out combinations with crossing diagonals
    has_crossing = False
    for pair in crossing_pairs:
        if switched[pair[0]] == 1 and switched[pair[1]] == 1:
            has_crossing = True
    if has_crossing:
        continue

    # ids of edges that are on
    edge_ids = []
    for i in range(edge_count):
        if switched[i] == 1:
            edge_ids.append(i)

    # --- connectivity ---
    # for every node a list of its neighbours (only switched-on edges)
    neighbours = {}
    for i in edge_ids:
        a = from_node[i]
        b = to_node[i]
        if a not in neighbours:
            neighbours[a] = []
        if b not in neighbours:
            neighbours[b] = []
        neighbours[a].append(b)
        neighbours[b].append(a)

    # starting from one node, every reachable node is visited along the edges,
    # if all nodes are reached, the network is connected
    start = from_node[edge_ids[0]]
    visited = [start]
    to_visit = [start]
    while len(to_visit) > 0:
        node = to_visit.pop()
        for neighbour in neighbours[node]:
            if neighbour not in visited:
                visited.append(neighbour)
                to_visit.append(neighbour)

    if len(visited) == len(neighbours):
        connected = 1
    else:
        connected = 0

    # --- write the row ---
    combination_id = combination_id + 1
    connected_count = connected_count + connected

    edges_text = ""
    for i in edge_ids:
        if edges_text != "":
            edges_text = edges_text + ","
        edges_text = edges_text + str(i)

    row = [combination_id] + switched + [edges_text, connected]
    writer.writerow(row)

f.close()


# check - should be 331 775 combinations, 268 629 of them connected
print("Combinations:", combination_id)
print("Connected:", connected_count)
