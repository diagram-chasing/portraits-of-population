import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.offsetbox import OffsetImage, AnnotationBbox
from PIL import Image
from tqdm import tqdm
import math

# ── configuration ────────────────────────────────────────────────────────────
BASE = os.path.dirname(__file__)
FIGURES_DIR = os.path.join(BASE, "../../src/lib/assets/figures")
CSV_PATH = os.path.join(BASE, "census_features.csv")
OUT_DIR = os.path.join(BASE, "output")
os.makedirs(OUT_DIR, exist_ok=True)

THUMB_PX = 64       # thumbnail size in pixels
DPI = 150

# Zoom levels (fraction of data-unit per thumbnail)
ZOOM_GRID = 0.45        # used for grid and strip layouts
ZOOM_SCATTER = 0.35      # used for UMAP scatter
ZOOM_GALLERY = 0.55      # used for uncommon forms gallery

# ── load data ────────────────────────────────────────────────────────────────
print("Loading data...")
df = pd.read_csv(CSV_PATH)
df["category"] = df["category"].fillna("Uncategorized")
df["primary_topic"] = df["primary_topic"].fillna("other")
print(f"  {len(df)} images loaded")

# ── thumbnail cache ──────────────────────────────────────────────────────────
THUMB_CACHE = {}

def get_thumbnail(folder_id, filename, size=THUMB_PX):
    key = (folder_id, filename, size)
    if key in THUMB_CACHE:
        return THUMB_CACHE[key]
    path = os.path.join(FIGURES_DIR, str(folder_id), "images", str(filename))
    try:
        img = Image.open(path).convert("RGB").resize((size, size), Image.LANCZOS)
        img = np.array(img)
    except Exception:
        img = None
    THUMB_CACHE[key] = img
    return img


def preload_thumbnails(df_subset, size=THUMB_PX):
    """Preload all thumbnails into cache."""
    for _, row in tqdm(df_subset.iterrows(), total=len(df_subset), desc="Loading thumbnails"):
        get_thumbnail(row["folder_id"], row["filename"], size)


# ── shared layout helpers ────────────────────────────────────────────────────
def _place_thumbnail(ax, img, x, y, zoom=ZOOM_GRID, alpha=1.0):
    """Place a thumbnail at data coordinates."""
    if img is None:
        return
    imagebox = OffsetImage(img, zoom=zoom)
    ab = AnnotationBbox(imagebox, (x, y), frameon=False, pad=0.0)
    ab.set_alpha(alpha)
    ax.add_artist(ab)


def _grid_layout(df_subset, out_name, title, zoom=ZOOM_GRID, aspect_ratio=1.5,
                 sort_col=None, label_left=None, label_right=None):
    """Arrange thumbnails in a rectangular grid, optionally sorted.

    Parameters
    ----------
    aspect_ratio : float
        Width-to-height ratio of the grid (cols/rows ≈ aspect_ratio).
    sort_col : str | None
        If given, sort the dataframe by this column before laying out.
    label_left / label_right : str | None
        Optional edge labels (e.g. for a spectrum layout).
    """
    print(f"\n{title}...")
    df_ordered = df_subset.sort_values(sort_col).reset_index(drop=True) if sort_col else df_subset

    n = len(df_ordered)
    cols = int(math.ceil(math.sqrt(n * aspect_ratio)))
    rows = int(math.ceil(n / cols))

    fig_w = cols * THUMB_PX / DPI + 1
    fig_h = rows * THUMB_PX / DPI + 2
    fig, ax = plt.subplots(figsize=(min(fig_w, 50), max(fig_h, 4)), dpi=DPI)

    for i, (_, row) in enumerate(df_ordered.iterrows()):
        c = i % cols
        r = i // cols
        img = get_thumbnail(row["folder_id"], row["filename"])
        _place_thumbnail(ax, img, c, r, zoom=zoom)

    ax.set_xlim(-1, cols)
    ax.set_ylim(rows, -1.5)
    ax.axis("off")
    ax.set_title(title, fontsize=10, pad=10)

    if label_left:
        ax.text(0, -0.8, label_left, fontsize=7, ha="left", style="italic", color="#555")
    if label_right:
        ax.text(cols - 1, -0.8, label_right, fontsize=7, ha="right", style="italic", color="#555")

    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, out_name), dpi=DPI, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"  Saved {out_name}")


def _column_layout(df_subset, group_col, out_name, title, zoom=ZOOM_GRID):
    """Arrange thumbnails in vertical columns, one per group.

    Parameters
    ----------
    group_col : str
        Column to group by (each unique value gets a column).
    """
    print(f"\n{title}...")
    group_order = df_subset[group_col].value_counts().index.tolist()
    groups = {g: df_subset[df_subset[group_col] == g].reset_index(drop=True) for g in group_order}

    n_cols = len(group_order)
    max_rows = max(len(g) for g in groups.values())
    spacing = 1.0

    fig_w = n_cols * spacing * THUMB_PX / DPI + 2
    fig_h = (max_rows + 3) * THUMB_PX / DPI * 0.6 + 1
    fig, ax = plt.subplots(figsize=(min(fig_w, 40), min(fig_h, 60)), dpi=DPI)

    for col_i, group_name in enumerate(group_order):
        grp = groups[group_name]
        x_center = col_i * spacing
        ax.text(x_center, -1.2, f"{group_name}\n({len(grp)})", ha="center", va="bottom",
                fontsize=4, fontweight="bold")
        for row_i, (_, row) in enumerate(grp.iterrows()):
            img = get_thumbnail(row["folder_id"], row["filename"])
            _place_thumbnail(ax, img, x_center, row_i, zoom=zoom)

    ax.set_xlim(-1, n_cols * spacing)
    ax.set_ylim(max_rows + 0.5, -2)
    ax.axis("off")
    ax.set_title(title, fontsize=10, pad=10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, out_name), dpi=DPI, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print(f"  Saved {out_name}")


# ══════════════════════════════════════════════════════════════════════════════
# Layout 1 — The Wall (simple grid of all thumbnails)
# ══════════════════════════════════════════════════════════════════════════════
def layout_wall(df):
    _grid_layout(df, "1_wall.png",
                 title="The Corpus — 754 Census Visualizations",
                 aspect_ratio=1.5)


# ══════════════════════════════════════════════════════════════════════════════
# Layout 2 — Grouped by Form (columns = category)
# ══════════════════════════════════════════════════════════════════════════════
def layout_grouped_by_form(df):
    _column_layout(df, "category", "2_grouped_by_form.png",
                   title="Grouped by Chart Type")


# ══════════════════════════════════════════════════════════════════════════════
# Layout 3 — Grouped by Topic (columns = topic)
# ══════════════════════════════════════════════════════════════════════════════
def layout_grouped_by_topic(df):
    _column_layout(df, "primary_topic", "3_grouped_by_topic.png",
                   title="Grouped by Topic")


# ══════════════════════════════════════════════════════════════════════════════
# Layout 4 — UMAP Scatter (thumbnails at embedding positions)
# ══════════════════════════════════════════════════════════════════════════════
def layout_umap_scatter(df):
    print("\nLayout 4: UMAP Scatter...")
    df_valid = df.dropna(subset=["umap_x", "umap_y"]).copy()

    fig, ax = plt.subplots(figsize=(20, 16), dpi=DPI)

    for _, row in tqdm(df_valid.iterrows(), total=len(df_valid), desc="  Placing thumbnails"):
        img = get_thumbnail(row["folder_id"], row["filename"])
        _place_thumbnail(ax, img, row["umap_x"], row["umap_y"], zoom=ZOOM_SCATTER)

    ax.set_xlim(df_valid["umap_x"].min() - 1, df_valid["umap_x"].max() + 1)
    ax.set_ylim(df_valid["umap_y"].min() - 1, df_valid["umap_y"].max() + 1)
    ax.axis("off")
    ax.set_title("Visual Similarity Space (UMAP of ResNet50 Embeddings)", fontsize=12, pad=10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "4_umap_scatter.png"), dpi=DPI, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print("  Saved 4_umap_scatter.png")


# ══════════════════════════════════════════════════════════════════════════════
# Layout 5 — Hand-Craftedness Spectrum (sorted strip)
# ══════════════════════════════════════════════════════════════════════════════
def layout_handcraft_spectrum(df):
    _grid_layout(df, "5_handcraft_spectrum.png",
                 title="Hand-Craftedness Spectrum",
                 sort_col="handcraft_score", aspect_ratio=4.0,
                 label_left="← Geometric / Mechanical",
                 label_right="Organic / Hand-drawn →")


# ══════════════════════════════════════════════════════════════════════════════
# Layout 6 — Uncommon Forms Gallery (rare types highlighted)
# ══════════════════════════════════════════════════════════════════════════════
def layout_uncommon_forms(df):
    print("\nLayout 6: Uncommon Forms Gallery...")
    cat_counts = df["category"].value_counts()
    rare_cats = cat_counts[cat_counts < 15].index.tolist()
    print(f"  Rare forms: {rare_cats}")

    n_rare = len(rare_cats)
    max_per_row = max(cat_counts[rare_cats])
    row_spacing = 1.3

    fig_h = n_rare * THUMB_PX / DPI * 1.2 + 2
    fig_w = (max_per_row + 4) * THUMB_PX / DPI * 0.8 + 2
    fig, ax = plt.subplots(figsize=(min(fig_w, 30), min(fig_h, 20)), dpi=DPI)

    for row_i, cat in enumerate(rare_cats):
        grp = df[df["category"] == cat].reset_index(drop=True)
        y = row_i * row_spacing
        ax.text(-0.5, y, f"{cat} ({len(grp)})", ha="right", va="center",
                fontsize=5, fontweight="bold")
        for col_i, (_, row) in enumerate(grp.iterrows()):
            img = get_thumbnail(row["folder_id"], row["filename"])
            _place_thumbnail(ax, img, col_i, y, zoom=ZOOM_GALLERY)

    ax.set_xlim(-3, max_per_row + 1)
    ax.set_ylim(n_rare * row_spacing, -1)
    ax.axis("off")
    ax.set_title("Uncommon Visualization Forms", fontsize=10, pad=10)
    plt.tight_layout()
    plt.savefig(os.path.join(OUT_DIR, "6_uncommon_forms.png"), dpi=DPI, bbox_inches="tight",
                facecolor="white", edgecolor="none")
    plt.close(fig)
    print("  Saved 6_uncommon_forms.png")


# ══════════════════════════════════════════════════════════════════════════════
# Main
# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    print("Preloading thumbnails...")
    preload_thumbnails(df)
    print(f"  {len(THUMB_CACHE)} thumbnails loaded\n")

    layout_wall(df)
    layout_grouped_by_form(df)
    layout_grouped_by_topic(df)
    layout_umap_scatter(df)
    layout_handcraft_spectrum(df)
    layout_uncommon_forms(df)

    print(f"\nAll layouts saved to {OUT_DIR}/")
