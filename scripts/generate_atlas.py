"""
Generate a sprite atlas for TsneExplorer thumbnails.

Reads tsne_layout.json, resizes each figure to 64×64 thumbnails,
packs them into a single atlas image + PixiJS-compatible JSON manifest.

Outputs:
  static/atlas/thumbnails.webp   — sprite atlas image
  static/atlas/thumbnails.json   — PixiJS Spritesheet manifest

Usage (run from repo root):
    python scripts/generate_atlas.py
"""

import json
import math
import os

from PIL import Image

# ── Config ────────────────────────────────────────────────────────────────────
FIGURES_DIR = "src/lib/assets/figures"
LAYOUT_JSON = "src/lib/assets/images/tsne_layout.json"
OUTPUT_DIR = "static/atlas"
THUMB_SIZE = 128
BG_COLOR = (248, 245, 240)  # #f8f5f0
ATLAS_COLS = 27
WEBP_QUALITY = 80


def main():
    with open(LAYOUT_JSON, encoding="utf-8") as f:
        layout = json.load(f)

    figures = layout["figures"]
    n = len(figures)
    cols = ATLAS_COLS
    rows = math.ceil(n / cols)
    atlas_w = cols * THUMB_SIZE
    atlas_h = rows * THUMB_SIZE

    print(f"Figures: {n}, Atlas: {cols}×{rows} = {atlas_w}×{atlas_h}px")

    atlas = Image.new("RGB", (atlas_w, atlas_h), BG_COLOR)
    frames = {}
    missing = 0

    for i, fig in enumerate(figures):
        col = i % cols
        row = i // cols
        ax = col * THUMB_SIZE
        ay = row * THUMB_SIZE

        img_path = os.path.join(
            FIGURES_DIR, fig["folder_id"], "images", fig["filename"]
        )

        frame_key = f"{fig['folder_id']}/{fig['filename']}"

        if not os.path.exists(img_path):
            missing += 1
            # Leave as background color, still register frame
            frames[frame_key] = {
                "frame": {"x": ax, "y": ay, "w": THUMB_SIZE, "h": THUMB_SIZE},
                "rotated": False,
                "trimmed": False,
                "spriteSourceSize": {"x": 0, "y": 0, "w": THUMB_SIZE, "h": THUMB_SIZE},
                "sourceSize": {"w": THUMB_SIZE, "h": THUMB_SIZE},
            }
            continue

        try:
            img = Image.open(img_path).convert("RGB")
        except Exception as e:
            print(f"  [warn] cannot open {img_path}: {e}")
            missing += 1
            frames[frame_key] = {
                "frame": {"x": ax, "y": ay, "w": THUMB_SIZE, "h": THUMB_SIZE},
                "rotated": False,
                "trimmed": False,
                "spriteSourceSize": {"x": 0, "y": 0, "w": THUMB_SIZE, "h": THUMB_SIZE},
                "sourceSize": {"w": THUMB_SIZE, "h": THUMB_SIZE},
            }
            continue

        # Center-crop to square, then resize to THUMB_SIZE
        w, h = img.size
        side = min(w, h)
        left = (w - side) // 2
        top = (h - side) // 2
        thumb = img.crop((left, top, left + side, top + side))
        thumb = thumb.resize((THUMB_SIZE, THUMB_SIZE), Image.LANCZOS)

        atlas.paste(thumb, (ax, ay))

        frames[frame_key] = {
            "frame": {"x": ax, "y": ay, "w": THUMB_SIZE, "h": THUMB_SIZE},
            "rotated": False,
            "trimmed": False,
            "spriteSourceSize": {"x": 0, "y": 0, "w": THUMB_SIZE, "h": THUMB_SIZE},
            "sourceSize": {"w": THUMB_SIZE, "h": THUMB_SIZE},
        }

        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{n}")

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # Save atlas image
    webp_path = os.path.join(OUTPUT_DIR, "thumbnails.webp")
    atlas.save(webp_path, "WEBP", quality=WEBP_QUALITY)
    webp_size = os.path.getsize(webp_path)
    print(f"Atlas image: {webp_path} ({webp_size / 1024:.0f} KB)")

    # Save PixiJS Spritesheet JSON
    manifest = {
        "frames": frames,
        "meta": {
            "image": "thumbnails.webp",
            "format": "RGBA8888",
            "size": {"w": atlas_w, "h": atlas_h},
            "scale": "1",
        },
    }

    json_path = os.path.join(OUTPUT_DIR, "thumbnails.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, separators=(",", ":"))

    json_size = os.path.getsize(json_path)
    print(f"Atlas manifest: {json_path} ({json_size / 1024:.0f} KB)")

    if missing:
        print(f"Missing/broken images: {missing}")

    print(f"\nDone — {len(frames)} frames")


if __name__ == "__main__":
    main()
