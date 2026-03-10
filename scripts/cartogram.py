"""
Grid cartogram for Portrait of Population.
Each state gets exactly N squares (one per non-removed figure),
arranged to approximate the state's geographic shape.
All squares are equal size with guaranteed gaps between states.

Approach:
1. For each state, rasterize its outline into a small local grid,
   pick exactly N cells → a "tile"
2. Place all tiles on a shared grid at geographic centroid positions
3. Resolve overlaps by pushing tiles apart (force-directed)
"""

import csv
import json
from collections import defaultdict

import geopandas as gpd
import numpy as np
from shapely.geometry import box, mapping

FOLDER_TO_STATE = {
    "12352_1981_POR": "Meghalaya",
    "26030_1971_POR": "Gujarat",
    "26039_1971_POR": "Goa",
    "26075_1971_POR": "Gujarat",
    "26592_1971_POR": "Assam",
    "26782_1971_POR": "Jammu & Kashmir",
    "28774_1981_POR": "Tamil Nadu",
    "28778_1981_POR": "Himachal Pradesh",
    "28809_1981_POR": "Nagaland",
    "28939_1981_POR": "Chandigarh",
    "29034_1981_POR": "Andaman & Nicobar Island",
    "29147_1981_POR": "Lakshadweep",
    "29228_1981_POR": "Karnataka",
    "29233_1981_POR": "Jammu & Kashmir",
    "29246_1981_POR": "Lakshadweep",
    "29248_1981_POR": "NCT of Delhi",
    "29337_1981_POR": "Sikkim",
    "29594_1981_POR": "Gujarat",
    "38856_1971_POR": "Lakshadweep",
    "39324_1981_POR": "Andhra Pradesh",
    "40177_1981_POR": "Tripura",
    "40830_1971_POR": "Odisha",
    "42291_1971_POR-1": "Karnataka",
    "42_39965_1991_POR": "Karnataka",
    "44930_1971_POR": "Nagaland",
    "45415_1971_POR": "Himachal Pradesh",
    "45838_1971_POR": "Arunachal Pradesh",
    "46334_1981_POR": "Mizoram",
    "47080_1971_POR-1": "Puducherry",
    "47102_1981_POR": "Madhya Pradesh",
    "47552_1971_POR": "Tripura",
    "47893_1981_POR": "Arunachal Pradesh",
    "47965_1971_POR": "Andaman & Nicobar Island",
    "48837_1971_POR": "Uttar Pradesh",
    "48862_1971_POR": "NCT of Delhi",
    "50230_1981_POR": "Haryana",
    "50298_1971_POR": "Manipur",
    "50651_1981_POR": "Maharashtra",
    "51255_1981_POR": "Manipur",
    "51680_1971_POR": "Tamil Nadu",
    "52043_1971_POR": "Kerala",
    "52213_1981_POR": "Odisha",
    "55275_1981_POR": "Rajasthan",
}


def count_figures_per_state(metadata_csv):
    state_counts = {}
    state_figures = {}
    with open(metadata_csv, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            if row.get("remove", "").strip().lower() == "true":
                continue
            folder_id = row["folder_id"].strip()
            state = FOLDER_TO_STATE.get(folder_id)
            if state is None:
                print(f"WARNING: no state mapping for folder_id={folder_id}")
                continue
            state_counts[state] = state_counts.get(state, 0) + 1
            state_figures.setdefault(state, []).append({
                "folder_id": folder_id,
                "filename": row["filename"].strip(),
                "title": row.get("title", "").strip(),
                "category": row.get("category", "").strip(),
            })
    return state_counts, state_figures


def rasterize_state(geom, n_cells):
    """Rasterize a state geometry into exactly n_cells on a local grid.
    Returns a list of (col, row) offsets relative to the tile's origin."""
    if n_cells <= 0 or geom.is_empty:
        return []

    minx, miny, maxx, maxy = geom.bounds
    # Choose a local cell size that over-generates by ~2x
    area = geom.area
    local_cell = np.sqrt(area / (n_cells * 2))
    if local_cell <= 0:
        local_cell = max(maxx - minx, maxy - miny) / max(1, np.sqrt(n_cells))

    candidates = []
    cols = int(np.ceil((maxx - minx) / local_cell)) + 1
    rows = int(np.ceil((maxy - miny) / local_cell)) + 1

    for c in range(cols):
        for r in range(rows):
            x = minx + c * local_cell
            y = miny + r * local_cell
            cell = box(x, y, x + local_cell, y + local_cell)
            inter = geom.intersection(cell)
            if inter.area > 0:
                coverage = inter.area / cell.area
                candidates.append((c, r, coverage))

    # Pick top N by coverage
    candidates.sort(key=lambda x: -x[2])
    selected = [(c, r) for c, r, _ in candidates[:n_cells]]

    if len(selected) < n_cells:
        # Fill remaining with neighbors of selected cells
        selected_set = set(selected)
        while len(selected) < n_cells:
            frontier = set()
            for c, r in selected_set:
                for nc, nr in [(c-1, r), (c+1, r), (c, r-1), (c, r+1)]:
                    if (nc, nr) not in selected_set:
                        frontier.add((nc, nr))
            if not frontier:
                break
            # Add frontier cells closest to centroid of current selection
            cx = np.mean([c for c, r in selected])
            cy = np.mean([r for c, r in selected])
            frontier = sorted(frontier, key=lambda p: (p[0] - cx)**2 + (p[1] - cy)**2)
            for p in frontier:
                if len(selected) >= n_cells:
                    break
                selected.append(p)
                selected_set.add(p)

    # Ensure the tile is connected — if not, keep the largest connected
    # component and grow it to n_cells
    selected = _make_connected(selected, n_cells)

    # Normalize so minimum col/row is 0
    min_c = min(c for c, r in selected)
    min_r = min(r for c, r in selected)
    return [(c - min_c, r - min_r) for c, r in selected]


def _make_connected(cells, n_cells):
    """Ensure cells form a single connected component.
    If disconnected, keep the largest component and grow outward."""
    cell_set = set(cells)

    # BFS to find connected components
    visited = set()
    components = []
    for cell in cell_set:
        if cell in visited:
            continue
        component = []
        queue = [cell]
        while queue:
            cur = queue.pop()
            if cur in visited or cur not in cell_set:
                continue
            visited.add(cur)
            component.append(cur)
            c, r = cur
            for nc, nr in [(c-1, r), (c+1, r), (c, r-1), (c, r+1)]:
                if (nc, nr) in cell_set and (nc, nr) not in visited:
                    queue.append((nc, nr))
        components.append(component)

    if len(components) <= 1:
        return cells

    # Keep largest component, grow to fill n_cells
    components.sort(key=len, reverse=True)
    selected = list(components[0])
    selected_set = set(selected)

    while len(selected) < n_cells:
        frontier = set()
        for c, r in selected_set:
            for nc, nr in [(c-1, r), (c+1, r), (c, r-1), (c, r+1)]:
                if (nc, nr) not in selected_set:
                    frontier.add((nc, nr))
        if not frontier:
            break
        cx = np.mean([c for c, r in selected])
        cy = np.mean([r for c, r in selected])
        frontier = sorted(frontier, key=lambda p: (p[0] - cx)**2 + (p[1] - cy)**2)
        for p in frontier:
            if len(selected) >= n_cells:
                break
            selected.append(p)
            selected_set.add(p)

    return selected


def build_cartogram(input_geojson, metadata_csv, output_file, cell_size_km=48, gap_cells=1, seed=None):
    """
    cell_size_km: side length of each square in kilometers
    gap_cells:    minimum number of empty cells between two states
    seed:         random seed (None = random each run)
    """
    rng = np.random.default_rng(seed)
    print(f"Seed: {seed}")

    state_counts, state_figures = count_figures_per_state(metadata_csv)
    total = sum(state_counts.values())
    print(f"Total figures (non-removed): {total}")
    for s, c in sorted(state_counts.items(), key=lambda x: -x[1]):
        print(f"  {s}: {c}")

    states_gdf = gpd.read_file(input_geojson)
    states_gdf = states_gdf.to_crs(epsg=7755)
    states_gdf = states_gdf.dissolve(by="ST_NM", as_index=False)
    state_geoms = {row["ST_NM"]: row.geometry for _, row in states_gdf.iterrows()}

    cell_size = cell_size_km * 1000

    # ------------------------------------------------------------------
    # Step 1: Build a tile (shape) for each state
    # ------------------------------------------------------------------
    tiles = {}  # state -> list of (dc, dr) offsets
    centroids = {}  # state -> (cx, cy) in projected coords

    for state_name, n_needed in state_counts.items():
        geom = state_geoms.get(state_name)
        if geom is None or geom.is_empty:
            # Fallback: compact square-ish tile
            side = int(np.ceil(np.sqrt(n_needed)))
            tile = []
            for c in range(side):
                for r in range(side):
                    if len(tile) < n_needed:
                        tile.append((c, r))
            tiles[state_name] = tile
            # Use neighbor state centroid or (0,0) as position
            centroids[state_name] = (0, 0)
            continue

        tiles[state_name] = rasterize_state(geom, n_needed)
        cent = geom.centroid
        centroids[state_name] = (cent.x, cent.y)
        print(f"  {state_name}: tile has {len(tiles[state_name])} cells")

    # ------------------------------------------------------------------
    # Step 2: Place tiles on a shared grid
    # Convert geographic centroids to grid positions
    # ------------------------------------------------------------------
    # Grid origin: use the minimum centroid minus padding
    all_cx = [centroids[s][0] for s in state_counts]
    all_cy = [centroids[s][1] for s in state_counts]
    ox = min(all_cx) - cell_size * 10
    oy = min(all_cy) - cell_size * 10

    # Place each tile centered on its geographic centroid
    placements = {}  # state -> (base_col, base_row) on shared grid
    for state_name in state_counts:
        cx, cy = centroids[state_name]
        # Center the tile on the centroid
        tile = tiles[state_name]
        tile_cx = np.mean([c for c, r in tile])
        tile_cy = np.mean([r for c, r in tile])
        base_col = int(round((cx - ox) / cell_size - tile_cx))
        base_row = int(round((cy - oy) / cell_size - tile_cy))
        placements[state_name] = (base_col, base_row)

    # ------------------------------------------------------------------
    # Step 3: Resolve overlaps with force-directed displacement
    # Two tiles conflict if any of their cells (with gap) overlap
    # ------------------------------------------------------------------
    def get_occupied(state):
        """Get all grid cells occupied by a state (including gap buffer)."""
        bc, br = placements[state]
        cells = set()
        for dc, dr in tiles[state]:
            cells.add((bc + dc, br + dr))
        return cells

    def get_buffered(state):
        """Get all grid cells in the gap zone around a state."""
        bc, br = placements[state]
        buffered = set()
        for dc, dr in tiles[state]:
            gc, gr = bc + dc, br + dr
            for ddc in range(-gap_cells, gap_cells + 1):
                for ddr in range(-gap_cells, gap_cells + 1):
                    buffered.add((gc + ddc, gr + ddr))
        return buffered

    def find_conflicts():
        """Find pairs of states whose tiles + gap buffers overlap."""
        conflicts = []
        states = list(state_counts.keys())
        for i, s1 in enumerate(states):
            cells1 = get_occupied(s1)
            buf1 = get_buffered(s1)
            for s2 in states[i+1:]:
                cells2 = get_occupied(s2)
                buf2 = get_buffered(s2)
                # Conflict if s1's cells overlap s2's buffer or vice versa
                if cells1 & buf2 or cells2 & buf1:
                    conflicts.append((s1, s2))
        return conflicts

    print(f"\nResolving tile overlaps...")
    for iteration in range(300):
        conflicts = find_conflicts()
        if not conflicts:
            print(f"  No conflicts after {iteration} iterations")
            break

        if iteration % 50 == 0:
            print(f"  Iteration {iteration}: {len(conflicts)} conflicts")

        # Accumulate displacement vectors for each state
        displace = defaultdict(lambda: [0.0, 0.0])

        for s1, s2 in conflicts:
            bc1, br1 = placements[s1]
            bc2, br2 = placements[s2]

            t1 = tiles[s1]
            t2 = tiles[s2]
            c1x = bc1 + np.mean([c for c, r in t1])
            c1y = br1 + np.mean([r for c, r in t1])
            c2x = bc2 + np.mean([c for c, r in t2])
            c2y = br2 + np.mean([r for c, r in t2])

            dx = c2x - c1x
            dy = c2y - c1y
            dist = max(np.sqrt(dx*dx + dy*dy), 0.01)
            dx /= dist
            dy /= dist

            # Stronger push: scale with iteration to escape oscillation
            strength = 1 + iteration * 0.02
            n1 = state_counts[s1]
            n2 = state_counts[s2]
            # Weight: smaller states move more
            w1 = n2 / (n1 + n2)
            w2 = n1 / (n1 + n2)

            # Add jitter to break symmetry
            jx = rng.normal(0, 0.3)
            jy = rng.normal(0, 0.3)

            displace[s1][0] += (-dx + jx) * w1 * strength
            displace[s1][1] += (-dy + jy) * w1 * strength
            displace[s2][0] += (dx + jx) * w2 * strength
            displace[s2][1] += (dy + jy) * w2 * strength

        # Apply displacements
        for state, (ddx, ddy) in displace.items():
            bc, br = placements[state]
            # Round to integer grid steps (at least 1 cell if nonzero)
            mx = int(np.sign(ddx)) * max(1, int(round(abs(ddx)))) if abs(ddx) > 0.3 else 0
            my = int(np.sign(ddy)) * max(1, int(round(abs(ddy)))) if abs(ddy) > 0.3 else 0
            placements[state] = (bc + mx, br + my)

    # Check final conflicts
    conflicts = find_conflicts()
    if conflicts:
        print(f"  WARNING: {len(conflicts)} unresolved conflicts remain")
        for s1, s2 in conflicts[:5]:
            print(f"    {s1} <-> {s2}")

    # ------------------------------------------------------------------
    # Step 4: Export as GeoJSON in WGS84
    # ------------------------------------------------------------------
    all_features = []
    for state_name in sorted(state_counts.keys()):
        bc, br = placements[state_name]
        tile = tiles[state_name]
        figures = state_figures.get(state_name, [])

        # Sort tile cells top-to-bottom, left-to-right
        tile_sorted = sorted(tile, key=lambda p: (-p[1], p[0]))

        for i, (dc, dr) in enumerate(tile_sorted):
            gc = bc + dc
            gr = br + dr
            x = ox + gc * cell_size
            y = oy + gr * cell_size
            cell_geom = box(x, y, x + cell_size, y + cell_size)

            cell_gdf = gpd.GeoDataFrame(geometry=[cell_geom], crs="EPSG:7755")
            cell_wgs = cell_gdf.to_crs(epsg=4326).geometry.values[0]

            props = {
                "state": state_name,
                "grid_col": gc,
                "grid_row": gr,
            }
            if i < len(figures):
                props.update(figures[i])

            all_features.append({
                "type": "Feature",
                "properties": props,
                "geometry": mapping(cell_wgs),
            })

    geojson = {"type": "FeatureCollection", "features": all_features}
    with open(output_file, "w") as f:
        json.dump(geojson, f)

    print(f"\nCartogram saved to {output_file} ({len(all_features)} cells)")


build_cartogram(
    input_geojson="scripts/india_states.geojson",
    metadata_csv="src/lib/assets/figures/metadata.csv",
    output_file="src/lib/data/cartogram.geojson",
    cell_size_km=56,  # side length of each square in km
    gap_cells=2,      # minimum empty cells between states
    seed=42,          # random seed (change for different layouts, None = random)
)
