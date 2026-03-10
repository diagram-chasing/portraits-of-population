"""
Add map (cartogram) coordinates + state labels to tsne_layout.json.

Usage: python scripts/add_map_coords.py
"""

import json
from collections import defaultdict

LAYOUT = "src/lib/assets/images/tsne_layout.json"
CENTROIDS = "src/lib/data/centroids.json.geojson"
CARTOGRAM = "src/lib/data/cartogram.geojson"

layout = json.load(open(LAYOUT))
geo = json.load(open(CENTROIDS))
carto = json.load(open(CARTOGRAM))

# Build lookup: (folder_id, filename) -> (grid_col, grid_row)
coord_map = {}
for feat in geo["features"]:
    p = feat["properties"]
    key = (p["folder_id"], p["filename"])
    coord_map[key] = (p["grid_col"], p["grid_row"])

# Build lookup: (folder_id, filename) -> state
state_map = {}
for feat in carto["features"]:
    p = feat["properties"]
    state_map[(p["folder_id"], p["filename"])] = p["state"]

# Get bounds and offset so min is 0
all_cols = [v[0] for v in coord_map.values()]
all_rows = [v[1] for v in coord_map.values()]
min_col, max_col = min(all_cols), max(all_cols)
min_row, max_row = min(all_rows), max(all_rows)
map_w = max_col - min_col + 1
map_h = max_row - min_row + 1

# Add mx/my to each figure
state_cells = defaultdict(list)
matched = 0
for fig in layout["figures"]:
    key = (fig["folder_id"], fig["filename"])
    if key in coord_map:
        gc, gr = coord_map[key]
        fig["mx"] = gc - min_col
        fig["my"] = max_row - gr  # flip y
        matched += 1
        state = state_map.get(key)
        if state:
            state_cells[state].append((fig["mx"], fig["my"]))
    else:
        fig["mx"] = map_w // 2
        fig["my"] = map_h // 2

# Compute state label positions (centroid of each state's figures)
state_labels = []
for state, cells in sorted(state_cells.items()):
    cx = sum(c[0] for c in cells) / len(cells)
    cy = sum(c[1] for c in cells) / len(cells)
    state_labels.append({"name": state, "x": round(cx, 1), "y": round(cy, 1)})

layout["map_cols"] = map_w
layout["map_rows"] = map_h
layout["state_labels"] = state_labels

with open(LAYOUT, "w") as f:
    json.dump(layout, f, separators=(",", ":"))

print(f"Matched {matched}/{len(layout['figures'])} figures")
print(f"Map grid: {map_w}x{map_h}, {len(state_labels)} state labels")
