# Critical widths of edge pairs and combinations
#
# For every pair of edges that don't share a node the critical width W is
# found numerically (bisection - the buffers are widened until they
# overlap, chapter 3.2.4 of the thesis). The critical width of a combination
# is the smallest critical width of its pairs, i.e. the width where the
# first conflict appears.
# Every pair is also sorted into a conflict category (A, B, C) and its
# subvariant (B1, B2, C1, C2, chapter 3.2.5) and the critical width is
# predicted from the formula of the subvariant. All edges have the same
# width here (W1 = W2 = W). The formulas are checked by comparing with the
# numerical widths and by counting the overlapping pairs just above every
# predicted width (width_steps.csv).
#
# Subvariants (d = distance of the end node of edge 1 from the line of
# edge 2, s = how far the end node lies behind the end of edge 2,
# phi = angle between the edges):
#   A   parallel edges                        W = d
#   B1  end against side, phi = 90            W = 2d
#   B2  end against side, phi = 45            W = 2d / (1 + cos(phi))
#   C1  end against end, end over the edge    W = 2d / (1 + cos(phi))
#   C2  end against end, end beyond the edge  W = 2 max(d, s)  for phi = 90
#                                             W = 2 (d + s)    for phi = 45
#
# Reads edges.geojson and combinations.csv, writes pair_categories.csv,
# width_steps.csv and critical_widths.csv.
# Buffers are made by create_buffers() from create_buffers.py.

import csv
import math
import os

from shapely.geometry import LineString
from shapely.ops import nearest_points

from create_buffers import create_buffers, load_edges

folder = os.path.dirname(os.path.abspath(__file__))
SQRT2 = math.sqrt(2)
CATEGORIES = ["A", "B", "C"]
SUBVARIANTS = ["A", "B1", "B2", "C1", "C2"]  # A has no subvariants
MAX_WIDTH = 3.0  # wider than any conflict on the 2 x 2 grid
EPS = 1e-9

crossing_pairs = [[12, 13], [14, 15], [16, 17], [18, 19]]


# ---------- LOAD EDGES ----------

edges = load_edges()

coords = {}
nodes = {}
edge_by_id = {}
for edge in edges:
    edge_id = edge["properties"]["edge_id"]
    coords[edge_id] = [tuple(p) for p in edge["geometry"]["coordinates"]]
    nodes[edge_id] = [edge["properties"]["from_node"], edge["properties"]["to_node"]]
    edge_by_id[edge_id] = edge


# ---------- GEOMETRY HELPERS ----------

def direction(edge_id):
    """Unit vector of the edge (from its first to its second point)."""
    (x1, y1), (x2, y2) = coords[edge_id]
    length = math.hypot(x2 - x1, y2 - y1)
    return ((x2 - x1) / length, (y2 - y1) / length)


def angle(a, b):
    """Angle between the edges in degrees (0, 45 or 90)."""
    da = direction(a)
    db = direction(b)
    cos = abs(da[0] * db[0] + da[1] * db[1])
    return round(math.degrees(math.acos(min(1.0, cos))))


def end_node(edge_id, point):
    """The end node of the edge in this point, or None if the point is
    inside the edge."""
    for p in coords[edge_id]:
        if math.hypot(p[0] - point[0], p[1] - point[1]) < EPS:
            return p
    return None


def line_distance(point, edge_id):
    """Distance of a point from the (infinite) line through the edge."""
    (x1, y1), (x2, y2) = coords[edge_id]
    return abs((x2 - x1) * (y1 - point[1]) - (x1 - point[0]) * (y2 - y1)) / math.hypot(x2 - x1, y2 - y1)


def position_on_line(point, edge_id):
    """Position t of the perpendicular foot of the point on the line of the
    edge: t = 0 in the first node, t = 1 in the second node."""
    (x1, y1), (x2, y2) = coords[edge_id]
    dx, dy = x2 - x1, y2 - y1
    return ((point[0] - x1) * dx + (point[1] - y1) * dy) / (dx * dx + dy * dy)


def shift_behind_end(point, edge_id):
    """s - how far the foot of the point lies behind the nearer end of the
    edge (0 if the foot lies on the edge)."""
    t = position_on_line(point, edge_id)
    length = math.dist(coords[edge_id][0], coords[edge_id][1])
    if t < 0:
        return -t * length
    if t > 1:
        return (t - 1) * length
    return 0.0


def end_corners(edge_id, end):
    """The two corners of the flat end of the buffer in the end node,
    for a very thin buffer (only the direction to the corners matters)."""
    ux, uy = direction(edge_id)
    return [(end[0] - EPS * uy * k, end[1] + EPS * ux * k) for k in (1, -1)]


def end_lies_over(edge_1, end, edge_2):
    """Does the flat end of the buffer of edge 1 lie (at least partly) over
    edge 2? The corner(s) of the flat end nearest to edge 2 are projected
    on the line of edge 2."""
    corners = end_corners(edge_1, end)
    distances = [line_distance(c, edge_2) for c in corners]
    nearest = min(distances)
    for corner, dist in zip(corners, distances):
        if dist - nearest > EPS / 10:
            continue  # the farther corner (edges at 45 degrees)
        t = position_on_line(corner, edge_2)
        if -1e-12 <= t <= 1 + 1e-12:
            return True
    return False


# ---------- CATEGORY AND PREDICTED WIDTH ----------

def critical_width(subvariant, phi, d, s):
    """Predicted critical width for W1 = W2 = W."""
    if subvariant == "C2":
        if phi == 90:
            return 2 * max(d, s)
        return 2 * (d + s)
    return 2 * d / (1 + math.cos(math.radians(phi)))


def classify(a, b):
    """Return a dict with edge_1, edge_2, category, subvariant, phi, d, s
    and the predicted critical width for the edges a and b."""
    phi = angle(a, b)

    # A - parallel edges, the order of the edges does not matter
    if phi == 0:
        d = line_distance(coords[a][0], b)
        return {"edge_1": a, "edge_2": b, "category": "A", "subvariant": "A", "phi": 0,
                "d": d, "s": 0.0, "predicted": critical_width("A", 0, d, 0)}

    pa, pb = nearest_points(LineString(coords[a]), LineString(coords[b]))
    end_a = end_node(a, (pa.x, pa.y))
    end_b = end_node(b, (pb.x, pb.y))

    # B - the nearest point of one edge lies inside the other edge;
    # edge 1 is the one that points to the other edge with its end
    if end_a is None or end_b is None:
        if end_a is not None:
            edge_1, edge_2, end = a, b, end_a
        else:
            edge_1, edge_2, end = b, a, end_b
        d = line_distance(end, edge_2)
        # B1 - the edges are perpendicular, B2 - they make 45 degrees
        if phi == 90:
            subvariant = "B1"
        else:
            subvariant = "B2"
        return {"edge_1": edge_1, "edge_2": edge_2, "category": "B", "subvariant": subvariant,
                "phi": phi, "d": d, "s": 0.0, "predicted": critical_width(subvariant, phi, d, 0)}

    # C - the nearest points are end nodes of both edges. Edge 1 is the one
    # whose end lies (looking perpendicular to the other edge) over the end
    # of the other edge, or as near to it as possible (smallest s).
    options = []
    for edge_1, edge_2, end in [(a, b, end_a), (b, a, end_b)]:
        s = shift_behind_end(end, edge_2)
        d = line_distance(end, edge_2)
        options.append((round(s, 9), round(d, 9), -edge_1, edge_1, edge_2, end))
    options.sort()
    s, d, _, edge_1, edge_2, end = options[0]

    # C1 - the flat end of the buffer of edge 1 lies over edge 2,
    # C2 - it lies beyond the end of edge 2
    if end_lies_over(edge_1, end, edge_2):
        subvariant = "C1"
        s = 0.0
    else:
        subvariant = "C2"
    return {"edge_1": edge_1, "edge_2": edge_2, "category": "C", "subvariant": subvariant,
            "phi": phi, "d": d, "s": s, "predicted": critical_width(subvariant, phi, d, s)}


def buffers_overlap(buffers, a, b):
    """True if the buffers of edges a and b overlap (not only touch)."""
    return buffers[a].intersection(buffers[b]).area > 1e-12


def overlap(a, b, width):
    """True if the buffers of edges a and b of the given width overlap."""
    buffers = create_buffers([edge_by_id[a], edge_by_id[b]], width)
    return buffers_overlap(buffers, a, b)


def numeric_width(a, b):
    """Smallest width at which the buffers overlap, found by bisection."""
    if not overlap(a, b, MAX_WIDTH):
        return None  # never on this grid
    low = 0.0
    high = MAX_WIDTH
    for _ in range(40):
        middle = (low + high) / 2
        if overlap(a, b, middle):
            high = middle
        else:
            low = middle
    return high


# ---------- 1 + 2: ALL PAIRS ----------

# All pairs of edges that can get into a conflict are found. For each pair
# the critical width is found numerically and also computed from the formula
# of its subvariant, both are saved to pair_categories.csv.

candidates = []  # pairs without a common node, not crossing (106 pairs)
edge_count = len(edges)
for a in range(edge_count):
    for b in range(a + 1, edge_count):
        if nodes[b][0] in nodes[a] or nodes[b][1] in nodes[a]:
            continue  # common node - not a conflict
        if [a, b] in crossing_pairs:
            continue  # crossing diagonals - handled separately
        candidates.append([a, b])

pairs = []  # dicts from classify() + pair_id, edge_a, edge_b, numeric
for a, b in candidates:
    numeric = numeric_width(a, b)
    if numeric is None:
        continue  # the buffers never overlap (e.g. 0 and 3)
    pair = classify(a, b)
    pair["pair_id"] = len(pairs)
    pair["edge_a"] = a
    pair["edge_b"] = b
    pair["numeric"] = numeric
    pairs.append(pair)

with open(os.path.join(folder, "pair_categories.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["pair_id", "edge_1", "edge_2", "category", "subvariant", "phi", "d", "s",
                     "predicted_width", "numeric_width"])
    for p in pairs:
        writer.writerow([p["pair_id"], p["edge_1"], p["edge_2"], p["category"], p["subvariant"],
                         p["phi"], round(p["d"], 4), round(p["s"], 4),
                         round(p["predicted"], 4), round(p["numeric"], 4)])

# check of the formulas - should be close to 0
largest_difference = max(abs(p["predicted"] - p["numeric"]) for p in pairs)
print("Conflict pairs:", len(pairs))
for category in CATEGORIES:
    print("  ", category, sum(1 for p in pairs if p["category"] == category))
for subvariant in SUBVARIANTS:
    print("    ", subvariant, sum(1 for p in pairs if p["subvariant"] == subvariant))
print("Largest difference predicted vs numeric width:", largest_difference)


# ---------- 3: STEPS 0.10 ABOVE EVERY PREDICTED WIDTH ----------

# Second check of the formulas: buffers of all edges are made for several
# widths and the overlapping pairs are compared with the pairs that should
# overlap according to the predicted widths. Saved to width_steps.csv.
predicted_widths = sorted(set(round(p["predicted"], 4) for p in pairs))
# test a bit above every predicted width, so each step adds new pairs
steps = [round(w + 0.10, 2) for w in predicted_widths]
pair_subvariant = {(p["edge_a"], p["edge_b"]): p["subvariant"] for p in pairs}

with open(os.path.join(folder, "width_steps.csv"), "w", newline="", encoding="utf-8") as f:
    writer = csv.writer(f)
    writer.writerow(["width"] + SUBVARIANTS + ["total", "matches_prediction"])
    for width in steps:
        # buffers of all 20 edges for this width, every candidate pair is tested
        buffers = create_buffers(edges, width)
        found = [[a, b] for a, b in candidates if buffers_overlap(buffers, a, b)]
        # pairs that should overlap according to the formulas
        expected = [[p["edge_a"], p["edge_b"]] for p in pairs if p["predicted"] < width]
        counts = [sum(1 for a, b in found if pair_subvariant.get((a, b)) == v) for v in SUBVARIANTS]
        matches = sorted(found) == sorted(expected)  # same pairs in both lists
        writer.writerow([width] + counts + [len(found), matches])
        print("W =", width, dict(zip(SUBVARIANTS, counts)), "match:", matches)


# ---------- 4: CRITICAL WIDTH OF EVERY COMBINATION ----------

# For every combination from combinations.csv the conflict pairs with both
# edges switched on are taken, the smallest of their numerical widths is the
# critical width of the combination. Saved to critical_widths.csv together
# with the category and subvariant of the first conflict.
f_in = open(os.path.join(folder, "combinations.csv"), encoding="utf-8")
f_out = open(os.path.join(folder, "critical_widths.csv"), "w", newline="", encoding="utf-8")
reader = csv.DictReader(f_in)
writer = csv.writer(f_out)
writer.writerow(["combination_id", "critical_width", "first_conflict_category",
                 "first_conflict_subvariant"])

for row in reader:
    critical = None
    first = set()  # subvariants of the first conflict
    for p in pairs:
        # only pairs where both edges are switched on in this combination
        if row["e" + str(p["edge_a"])] == "1" and row["e" + str(p["edge_b"])] == "1":
            width = round(p["numeric"], 4)
            # keep the smallest width = the first conflict
            if critical is None or width < critical:
                critical = width
                first = {p["subvariant"]}
            elif width == critical:
                first.add(p["subvariant"])  # more subvariants at the same width
    if critical is None:
        writer.writerow([row["combination_id"], "", "", ""])  # never a conflict
    else:
        categories = sorted(set(v[0] for v in first))  # "B2" -> "B"
        writer.writerow([row["combination_id"], critical, " ".join(categories),
                         " ".join(sorted(first))])

f_in.close()
f_out.close()
print("Critical widths saved.")
