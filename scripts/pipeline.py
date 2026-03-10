"""
Usage:
    python scripts/pipeline.py              # runs everything
    python scripts/pipeline.py --step tsne  # just t-SNE + RasterFairy
    python scripts/pipeline.py --step cartogram
    python scripts/pipeline.py --step map   # add map coords to layout
    python scripts/pipeline.py --step atlas # just sprite atlas
"""

import argparse
import json
import os
from collections import defaultdict

FIGURES_DIR = "src/lib/assets/figures"
METADATA_CSV = os.path.join(FIGURES_DIR, "metadata.csv")
LAYOUT_JSON = "src/lib/data/layout.json"
GEOJSON_PATH = "src/lib/data/india_states.geojson"
CENTROIDS_PATH = "src/lib/data/centroids.geojson"
CARTOGRAM_PATH = "src/lib/data/cartogram.geojson"
ATLAS_DIR = "static/atlas"


def add_map_coords(layout_path, centroids_path, cartogram_path):
    """Add cartogram coordinates + state labels to layout JSON."""
    layout = json.load(open(layout_path))
    geo = json.load(open(centroids_path))
    carto = json.load(open(cartogram_path))

    coord_map = {}
    for feat in geo["features"]:
        p = feat["properties"]
        coord_map[(p["folder_id"], p["filename"])] = (p["grid_col"], p["grid_row"])

    state_map = {}
    for feat in carto["features"]:
        p = feat["properties"]
        state_map[(p["folder_id"], p["filename"])] = p["state"]

    all_cols = [v[0] for v in coord_map.values()]
    all_rows = [v[1] for v in coord_map.values()]
    min_col, max_col = min(all_cols), max(all_cols)
    min_row, max_row = min(all_rows), max(all_rows)
    map_w = max_col - min_col + 1
    map_h = max_row - min_row + 1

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

    # Build bboxes per state and a set of all occupied cells
    bboxes = {}
    for state, cells in state_cells.items():
        xs = [c[0] for c in cells]
        ys = [c[1] for c in cells]
        bboxes[state] = (min(xs), max(xs), min(ys), max(ys))

    occupied = set()
    for cells in state_cells.values():
        occupied.update(cells)

    CHAR_W = 0.45

    def label_hits_other_cluster(lx, ly, lw, lh, own_state):
        own = set(state_cells[own_state])
        for cx, cy in occupied:
            if (cx, cy) in own:
                continue
            if (lx + lw / 2 > cx and lx - lw / 2 < cx + 1 and
                    ly + lh / 2 > cy and ly - lh / 2 < cy + 1):
                return True
        return False

    # Place labels at cluster edges. The renderer uses `side` to anchor
    # the text flush against the edge, so no world-space gap is needed.
    state_labels = []
    for state in sorted(state_cells.keys()):
        min_x, max_x, min_y, max_y = bboxes[state]
        cx = (min_x + max_x) / 2
        cy = (min_y + max_y) / 2
        lw = len(state) * CHAR_W

        candidates = [
            (cx, min_y, "above"),
            (cx, max_y + 1, "below"),
            (max_x + 1, cy, "right"),
            (min_x, cy, "left"),
        ]

        best = candidates[0]
        for lx, ly, side in candidates:
            if not label_hits_other_cluster(lx, ly, lw, 1.0, state):
                best = (lx, ly, side)
                break

        state_labels.append({
            "name": state,
            "x": round(best[0], 1),
            "y": round(best[1], 1),
            "side": best[2],
        })

    layout["map_cols"] = map_w
    layout["map_rows"] = map_h
    layout["state_labels"] = state_labels

    with open(layout_path, "w") as f:
        json.dump(layout, f, separators=(",", ":"))

    print(f"Matched {matched}/{len(layout['figures'])} figures")
    print(f"Map grid: {map_w}x{map_h}, {len(state_labels)} state labels")


def run_step(step):
    if step in ("tsne", "all"):
        from tsne_layout import generate_tsne_layout
        print("=== t-SNE layout ===")
        generate_tsne_layout(FIGURES_DIR, METADATA_CSV, LAYOUT_JSON)

    if step in ("cartogram", "all"):
        from cartogram import generate_cartogram
        print("\n=== Cartogram ===")
        generate_cartogram(GEOJSON_PATH, METADATA_CSV, CARTOGRAM_PATH)

    if step in ("map", "all"):
        if step == "map":
            for path in (LAYOUT_JSON, CENTROIDS_PATH, CARTOGRAM_PATH):
                if not os.path.exists(path):
                    raise FileNotFoundError(f"map step requires {path} — run tsne + cartogram first")
        print("\n=== Map coordinates ===")
        add_map_coords(LAYOUT_JSON, CENTROIDS_PATH, CARTOGRAM_PATH)

    if step in ("atlas", "all"):
        from generate_atlas import generate_atlas
        print("\n=== Sprite atlas ===")
        generate_atlas(FIGURES_DIR, LAYOUT_JSON, ATLAS_DIR)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Portrait of Population data pipeline")
    parser.add_argument(
        "--step",
        choices=["tsne", "cartogram", "map", "atlas", "all"],
        default="all",
        help="Which pipeline step to run (default: all)",
    )
    args = parser.parse_args()
    run_step(args.step)
