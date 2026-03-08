"""
Generate two t-SNE layouts + RasterFairy grid for all non-removed figures.

  Visual t-SNE  — based on image pixel structure + colour
  Topical t-SNE — based on tags, category, title, description (TF-IDF)
  Grid          — RasterFairy snap of the visual t-SNE

Outputs: src/lib/assets/images/tsne_layout.json
  {
    "grid_cols": int, "grid_rows": int, "cell_size": int,
    "figures": [
      {
        "folder_id", "filename", "title", "category", "tags",
        "vx", "vy",        # visual t-SNE, normalised to grid coord space
        "tx", "ty",        # topical t-SNE, normalised to grid coord space
        "grid_col", "grid_row"
      }, ...
    ]
  }

Usage (run from repo root):
    python scripts/tsne_layout.py
"""

import csv
import json
import math
import os
import sys

import numpy as np
from PIL import Image
from sklearn.decomposition import PCA
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.manifold import TSNE
from sklearn.preprocessing import StandardScaler

# ── RasterFairy from local copy ──────────────────────────────────────────────
RF_PATH = os.path.join(os.path.dirname(__file__), "..", "docs", "RasterFairy-master")
sys.path.insert(0, os.path.abspath(RF_PATH))
import rasterfairy  # noqa: E402

# ── Config ────────────────────────────────────────────────────────────────────
FIGURES_DIR  = "src/lib/assets/figures"
METADATA_CSV = os.path.join(FIGURES_DIR, "metadata.csv")
OUTPUT_JSON  = "src/lib/assets/images/tsne_layout.json"

IMG_SIZE         = 64    # px for visual feature extraction
VISUAL_PCA_DIMS  = 100
TOPICAL_PCA_DIMS = 60
TSNE_PERPLEXITY  = 35
TSNE_ITERATIONS  = 1200
CELL_SIZE        = 60    # suggested display cell size in px
SEED             = 42


# ── Helpers ───────────────────────────────────────────────────────────────────
def parse_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def visual_features(img_path, size=IMG_SIZE):
    """
    64×64 grayscale pixel grid  (structure, shape, density)
  + RGB colour histogram 32 bins/ch  (palette)
  + per-channel mean, std  (brightness, contrast)
    """
    try:
        img = Image.open(img_path).convert("RGB")
    except Exception as e:
        print(f"  [warn] cannot open {img_path}: {e}")
        return None

    arr = np.array(img, dtype=np.float32)

    # 1. Grayscale pixel grid
    grey = img.convert("L").resize((size, size), Image.LANCZOS)
    pixel = np.array(grey, dtype=np.float32).flatten() / 255.0

    # 2. Colour histogram (32 bins per channel, L1-normalised)
    bins = 32
    n_px = arr.shape[0] * arr.shape[1]
    hist = []
    for ch in range(3):
        h, _ = np.histogram(arr[:, :, ch], bins=bins, range=(0, 256))
        hist.append(h.astype(np.float32) / n_px)
    hist = np.concatenate(hist)

    # 3. Per-channel stats (mean, std) → 6 values
    stats = np.concatenate([
        arr[:, :, ch].flatten() for ch in range(3)
    ])
    ch_stats = np.array([
        arr[:, :, 0].mean() / 255, arr[:, :, 0].std() / 255,
        arr[:, :, 1].mean() / 255, arr[:, :, 1].std() / 255,
        arr[:, :, 2].mean() / 255, arr[:, :, 2].std() / 255,
    ], dtype=np.float32)

    return np.concatenate([pixel, hist, ch_stats])


def topical_document(fig):
    """Concatenate metadata text fields into one string for TF-IDF."""
    tags = fig.get("tags", "").replace(";", " ").replace(",", " ")
    parts = [
        fig.get("category", ""),
        fig.get("title", ""),
        tags,
        fig.get("description", ""),
    ]
    return " ".join(p for p in parts if p)


def run_tsne(X, pca_dims, label):
    print(f"\n[{label}] Standardising {X.shape}…")
    X = StandardScaler().fit_transform(X)
    n = min(pca_dims, X.shape[0] - 1, X.shape[1])
    print(f"[{label}] PCA {X.shape[1]} → {n}…")
    X = PCA(n_components=n, random_state=SEED).fit_transform(X)
    print(f"[{label}] t-SNE (perplexity={TSNE_PERPLEXITY}, iter={TSNE_ITERATIONS})…")
    tsne = TSNE(
        n_components=2,
        perplexity=TSNE_PERPLEXITY,
        max_iter=TSNE_ITERATIONS,
        random_state=SEED,
        learning_rate="auto",
        init="pca",
    )
    return tsne.fit_transform(X)


def norm_to_grid(xy, cols, rows):
    """Normalise t-SNE output to grid coordinate space [0, cols-1] × [0, rows-1]."""
    x = xy[:, 0]; y = xy[:, 1]
    xn = (x - x.min()) / (x.max() - x.min()) * (cols - 1)
    yn = (y - y.min()) / (y.max() - y.min()) * (rows - 1)
    return xn, yn


def nearest_grid(n):
    """(cols, rows) with product >= n, roughly square."""
    cols = math.ceil(math.sqrt(n * 1.05))
    rows = math.ceil(n / cols)
    while cols * rows < n:
        cols += 1
    return cols, rows


# ── Main ──────────────────────────────────────────────────────────────────────
def main():
    # 1. Load + filter metadata
    all_rows = parse_csv(METADATA_CSV)
    figures  = [r for r in all_rows if r.get("remove", "").strip().lower() != "true"]
    print(f"Figures after filtering remove=true: {len(figures)}")

    # 2. Visual features
    print("\nExtracting visual features…")
    vis_feats, valid = [], []
    for i, fig in enumerate(figures):
        img_path = os.path.join(FIGURES_DIR, fig["folder_id"], "images", fig["filename"])
        f = visual_features(img_path)
        if f is not None:
            vis_feats.append(f)
            valid.append(fig)
        if (i + 1) % 50 == 0:
            print(f"  {i+1}/{len(figures)}")
    print(f"Valid images: {len(valid)}")

    # 3. Topical features (TF-IDF on same subset as valid images)
    print("\nBuilding topical TF-IDF features…")
    docs = [topical_document(fig) for fig in valid]
    tfidf = TfidfVectorizer(
        ngram_range=(1, 2),
        max_features=4000,
        sublinear_tf=True,
        min_df=2,
    )
    T = tfidf.fit_transform(docs).toarray().astype(np.float32)
    print(f"TF-IDF matrix: {T.shape}")

    # 4. Run both t-SNEs
    V = np.stack(vis_feats)
    xy_vis = run_tsne(V, VISUAL_PCA_DIMS,  "Visual")
    xy_top = run_tsne(T, TOPICAL_PCA_DIMS, "Topical")

    # 5. RasterFairy grid from visual t-SNE
    cols, rows = nearest_grid(len(valid))
    print(f"\nRasterFairy: {len(valid)} → {cols}×{rows}…")
    grid_xy, (actual_cols, actual_rows) = rasterfairy.transformPointCloud2D(
        xy_vis, target=(cols, rows)
    )
    print(f"  Grid: {actual_cols}×{actual_rows}")

    # 6. Normalise both t-SNEs into grid coord space
    vx, vy = norm_to_grid(xy_vis, actual_cols, actual_rows)
    tx, ty = norm_to_grid(xy_top, actual_cols, actual_rows)

    # 7. Write output
    out_figures = [
        {
            "folder_id": fig["folder_id"],
            "filename":  fig["filename"],
            "title":     fig["title"],
            "category":  fig["category"],
            "tags":      fig.get("tags", ""),
            "vx": round(float(vx[i]), 3),
            "vy": round(float(vy[i]), 3),
            "tx": round(float(tx[i]), 3),
            "ty": round(float(ty[i]), 3),
            "grid_col": int(grid_xy[i, 0]),
            "grid_row": int(grid_xy[i, 1]),
        }
        for i, fig in enumerate(valid)
    ]

    payload = {
        "grid_cols": actual_cols,
        "grid_rows": actual_rows,
        "cell_size": CELL_SIZE,
        "figures":   out_figures,
    }

    os.makedirs(os.path.dirname(OUTPUT_JSON), exist_ok=True)
    with open(OUTPUT_JSON, "w", encoding="utf-8") as f:
        json.dump(payload, f, separators=(",", ":"))

    print(f"\nDone → {OUTPUT_JSON}  ({len(out_figures)} figures)")


if __name__ == "__main__":
    main()
