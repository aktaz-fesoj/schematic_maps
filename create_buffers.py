import json
import os

from shapely.geometry import LineString, mapping

WIDTH = 1.10  # width used when the script is run on its own

folder = os.path.dirname(os.path.abspath(__file__))


def load_edges():
    """Edges from edges.geojson as a list of GeoJSON features."""
    with open(os.path.join(folder, "edges.geojson"), encoding="utf-8") as f:
        return json.load(f)["features"]


def create_buffers(edges, width):
    """Buffer of every edge for the width W.

    Returns a dictionary edge_id -> shapely polygon.
    """
    buffers = {}
    for edge in edges:
        line = LineString(edge["geometry"]["coordinates"])
        # cap_style="flat" -> the buffer ends straight in the end nodes of the edge
        buffers[edge["properties"]["edge_id"]] = line.buffer(width / 2, cap_style="flat")
    return buffers


def save_buffers(buffers, width, file_name):
    """Save the buffers to a GeoJSON file."""
    features = []
    for edge_id in buffers:
        features.append({
            "type": "Feature",
            "properties": {"edge_id": edge_id, "width": width},
            "geometry": mapping(buffers[edge_id]),
        })
    with open(file_name, "w", encoding="utf-8") as f:
        json.dump({"type": "FeatureCollection", "features": features}, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    edges = load_edges()
    buffers = create_buffers(edges, WIDTH)
    save_buffers(buffers, WIDTH, os.path.join(folder, "buffers.geojson"))

    # check - should be 20 buffers; a horizontal or vertical buffer has the area
    # 1 * W, a diagonal one sqrt(2) * W
    print("Buffers:", len(buffers), "W =", WIDTH)
    for edge_id in buffers:
        print("  edge", edge_id, "area", round(buffers[edge_id].area, 3))
