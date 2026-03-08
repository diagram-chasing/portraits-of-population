import os
import subprocess
import random
import glob
import math
import json

# --- Configuration ---
FIGURES_DIR = "src/lib/assets/figures"
OUTPUT_FILE = "src/lib/assets/images/final_collage.png"
TEMP_DIR = "temp_pieces"
CANVAS_WIDTH = 1920
CANVAS_HEIGHT = 1080
MAX_IMAGE_SIZE = 350  # Smaller pieces for a denser scrapbook feel
NUM_IMAGES = 100      # How many images to randomly pick from the pool
EXCLUDED_CATEGORIES = {"Table", "Photography"}
SEED = 422             # Set to None for a different result each run

def get_image_size(filepath):
    """Helper to get the width and height of an image using ImageMagick."""
    result = subprocess.run(
        ["magick", "identify", "-format", "%w %h", filepath],
        capture_output=True, text=True
    )
    w, h = result.stdout.strip().split()
    return int(w), int(h)

def random_polygon(w, h):
    """Generate an irregular polygon with more aggressive, scrapbooky cuts."""
    # More vertices (5-7) for organic torn-paper feel
    num_pts = random.randint(5, 7)
    points = []
    for k in range(num_pts):
        angle_frac = k / num_pts
        # Walk around the image perimeter with inward bite (up to 30%)
        t = angle_frac * 2 * math.pi
        # Base point on an ellipse, then shrink randomly inward
        bx = w / 2 + (w / 2) * math.cos(t)
        by = h / 2 + (h / 2) * math.sin(t)
        # Random inward pull
        shrink = random.uniform(0.70, 1.0)
        cx = w / 2 + (bx - w / 2) * shrink
        cy = h / 2 + (by - h / 2) * shrink
        # Small local jitter
        cx += random.randint(-int(w * 0.05), int(w * 0.05))
        cy += random.randint(-int(h * 0.05), int(h * 0.05))
        cx = max(0, min(int(cx), w))
        cy = max(0, min(int(cy), h))
        points.append(f"{cx},{cy}")
    return " ".join(points)

def create_scrapbook():
    random.seed(SEED)
    os.makedirs(TEMP_DIR, exist_ok=True)

    # Gather images from all subfolders, excluding certain categories via meta.json
    images = []
    for folder in os.listdir(FIGURES_DIR):
        folder_path = os.path.join(FIGURES_DIR, folder)
        images_path = os.path.join(folder_path, "images")
        if not os.path.isdir(images_path):
            continue

        # Build a set of filenames to exclude based on meta.json categories
        excluded_filenames = set()
        meta_path = os.path.join(folder_path, "meta.json")
        if os.path.exists(meta_path):
            with open(meta_path) as f:
                meta = json.load(f)
            for fig in meta.get("figures", []):
                if fig.get("category") in EXCLUDED_CATEGORIES:
                    excluded_filenames.add(fig["filename"])

        extensions = ('*.jpg', '*.jpeg', '*.png')
        for ext in extensions:
            for img in glob.glob(os.path.join(images_path, ext)) + glob.glob(os.path.join(images_path, ext.upper())):
                if os.path.basename(img) not in excluded_filenames:
                    images.append(img)

    if not images:
        print(f"No images found under '{FIGURES_DIR}'!")
        return

    images = random.sample(images, min(NUM_IMAGES, len(images)))
    num_images = len(images)
    print(f"Selected {num_images} images. Building the transparent canvas...")

    # 1. Create a fully transparent background canvas (xc:none)
    subprocess.run(["magick", "-size", f"{CANVAS_WIDTH}x{CANVAS_HEIGHT}", "xc:none", OUTPUT_FILE])

    # 2. Process each image
    for i, img in enumerate(images):
        print(f"Processing image {i+1}/{num_images}: {os.path.basename(img)}")

        # Step A: Resize ONLY if it's too big ('>' = shrink only)
        temp_base = os.path.join(TEMP_DIR, f"base_{i}.png")
        subprocess.run(["magick", img, "-resize", f"{MAX_IMAGE_SIZE}x{MAX_IMAGE_SIZE}>", temp_base])

        # Step B: Get the actual dimensions
        w, h = get_image_size(temp_base)

        # Step C: Irregular polygon mask — more scrapbooky cuts
        polygon_points = random_polygon(w, h)

        # Random rotation: wider range for scrapbook chaos
        angle = str(random.randint(-35, 35))
        temp_piece = os.path.join(TEMP_DIR, f"piece_{i}.png")

        # Border thickness: thinner, more natural
        border_size = random.randint(3, 8)

        # Step D: Create the individual scrapbook piece
        cmd = [
            "magick", temp_base,
            # Apply irregular polygon clipping mask
            "(", "-size", f"{w}x{h}", "xc:black", "-fill", "white",
            "-draw", f"polygon {polygon_points}", ")",
            "-alpha", "off", "-compose", "CopyOpacity", "-composite",

            # Thin white border (photo-print feel)
            "(", "+clone", "-channel", "A", "-morphology", "Dilate", f"Disk:{border_size}",
            "+channel", "-fill", "white", "-colorize", "100%", ")",
            "+swap", "-compose", "Over", "-composite",

            # Rotation
            "-background", "none", "-rotate", angle,

            # Subtle shadow: lower opacity, tighter blur, smaller offset
            "(", "+clone", "-background", "black", "-shadow", "20x1+2+2", ")",
            "+swap", "-background", "none", "-layers", "merge",

            temp_piece
        ]
        subprocess.run(cmd)

        # Step E: Final piece dimensions
        piece_w, piece_h = get_image_size(temp_piece)

        # Step F: Fully random placement — allow slight bleed off edges for realism
        bleed = 0.15
        final_x = random.randint(-int(piece_w * bleed), CANVAS_WIDTH - piece_w + int(piece_w * bleed))
        final_y = random.randint(-int(piece_h * bleed), CANVAS_HEIGHT - piece_h + int(piece_h * bleed))

        # Composite onto canvas
        subprocess.run([
            "magick", OUTPUT_FILE, temp_piece,
            "-geometry", f"{final_x:+d}{final_y:+d}",
            "-composite", OUTPUT_FILE
        ])

    print(f"Done! Your scrapbook collage is saved as {OUTPUT_FILE}")

if __name__ == "__main__":
    create_scrapbook()
