"""
Add map (cartogram) coordinates to tsne_layout.json from centroids GeoJSON.
Uses the cartogram's own grid_col/grid_row directly (each cell = 1 unique position).

Usage: python scripts/add_map_coords.py
"""

import json

LAYOUT = "src/lib/assets/images/tsne_layout.json"
CENTROIDS = "src/lib/data/centroids.json.geojson"

layout = json.load(open(LAYOUT))
geo = json.load(open(CENTROIDS))

# Build lookup: (folder_id, filename) -> (grid_col, grid_row)
coord_map = {}
for feat in geo["features"]:
    p = feat["properties"]
    key = (p["folder_id"], p["filename"])
    coord_map[key] = (p["grid_col"], p["grid_row"])

# Get bounds and offset so min is 0
all_cols = [v[0] for v in coord_map.values()]
all_rows = [v[1] for v in coord_map.values()]
min_col, max_col = min(all_cols), max(all_cols)
min_row, max_row = min(all_rows), max(all_rows)
map_w = max_col - min_col + 1
map_h = max_row - min_row + 1

# Cartogram y increases upward (projected CRS), but screen y increases downward → flip
matched = 0
for fig in layout["figures"]:
    key = (fig["folder_id"], fig["filename"])
    if key in coord_map:
        gc, gr = coord_map[key]
        fig["mx"] = gc - min_col
        fig["my"] = (max_row - gr)  # flip y
        matched += 1
    else:
        fig["mx"] = map_w // 2
        fig["my"] = map_h // 2

# Store cartogram grid dimensions
layout["map_cols"] = map_w
layout["map_rows"] = map_h

with open(LAYOUT, "w") as f:
    json.dump(layout, f, separators=(",", ":"))

print(f"Matched {matched}/{len(layout['figures'])} figures")
print(f"Map grid: {map_w}x{map_h}")
print(f"Wrote mx/my + map_cols/map_rows to {LAYOUT}")
