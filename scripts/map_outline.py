import json
import geopandas as gpd
from shapely.affinity import scale, translate
from shapely.geometry import MultiPolygon, Polygon

def generate_map_outline(india_geojson_path, carto_geojson_path, output_json_path):
    print("Loading original India geojson...")
    india_gdf = gpd.read_file(india_geojson_path)
    india_proj = india_gdf.to_crs(epsg=7755)

    print("Loading cartogram grid data...")
    carto_gdf = gpd.read_file(carto_geojson_path)
    carto_proj = carto_gdf.to_crs(epsg=7755)

    # Convert original India to unified shape
    india_unified = india_proj.geometry.buffer(100).union_all().buffer(-100)

    # Get bounds
    minx_i, miny_i, maxx_i, maxy_i = india_unified.bounds
    minx_c, miny_c, maxx_c, maxy_c = carto_proj.total_bounds
    
    # Scale to precisely stretch and fit the bounds of the cartogram
    scale_x = (maxx_c - minx_c) / (maxx_i - minx_i)
    scale_y = (maxy_c - miny_c) / (maxy_i - miny_i)
    scaled_india = scale(india_unified, xfact=scale_x, yfact=scale_y, origin=(minx_i, miny_i))
    translated_india = translate(scaled_india, xoff=(minx_c - minx_i), yoff=(miny_c - miny_i))

    # Simplify the resulting polygon to reduce detail/points in the output
    simplified = translated_india.simplify(5000, preserve_topology=True)
    
    if isinstance(simplified, Polygon):
        polygons = [simplified]
    else:
        polygons = list(simplified.geoms)

    # Process grid columns and rows to get mx, my coordinate offsets 
    all_cols = []
    all_rows = []
    # ox, oy are the origins of the entire cartogram grid according to cartogram.py offsets
    first_geom = carto_proj.geometry.iloc[0]
    first_col = carto_gdf.iloc[0]["grid_col"]
    first_row = carto_gdf.iloc[0]["grid_row"]
    
    CELL_SIZE = 56000
    minx, miny, maxx, maxy = first_geom.bounds
    ox = minx - first_col * CELL_SIZE
    oy = miny - first_row * CELL_SIZE
    
    for _, row in carto_gdf.iterrows():
        all_cols.append(row["grid_col"])
        all_rows.append(row["grid_row"])
        
    min_col = min(all_cols)
    max_row = max(all_rows)
    
    def transform_coords(coords):
        res = []
        for X, Y in coords:
            # First to grid col/row space
            gc = (X - ox) / CELL_SIZE
            gr = (Y - oy) / CELL_SIZE
            # Then to pipeline mx/my space (flip y axis)
            mx = gc - min_col
            my = max_row - gr
            res.append([round(mx, 2), round(my, 2)])
        return res

    out_polys = []
    for poly in polygons:
        poly_rings = []
        # Exterior ring
        poly_rings.append(transform_coords(poly.exterior.coords))
        # Interior rings
        for interior in poly.interiors:
            poly_rings.append(transform_coords(interior.coords))
        out_polys.append(poly_rings)
        
    payload = {"polygons": out_polys}
    
    with open(output_json_path, "w") as f:
        json.dump(payload, f, separators=(",", ":"))
        
    print(f"Saved {len(out_polys)} simplified polygon(s) to {output_json_path}")
    
if __name__ == "__main__":
    generate_map_outline(
        "src/lib/data/india_states.geojson",
        "src/lib/data/cartogram.geojson",
        "src/lib/data/india-outline.json"
    )
