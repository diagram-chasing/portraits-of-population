import numpy as np
import pandas as pd
import os
from scipy.stats import entropy as scipy_entropy
from skimage.color import rgb2gray
from skimage.filters import threshold_otsu, sobel_h, sobel_v, laplace
from skimage.measure import shannon_entropy, label
from scipy.ndimage import distance_transform_edt
from sklearn.preprocessing import RobustScaler
import torch
import torchvision.models as models
import torchvision.transforms as transforms
from PIL import Image
import umap
from tqdm import tqdm

# ── configuration ────────────────────────────────────────────────────────────
BASE = os.path.dirname(__file__)
FIGURES_DIR  = os.path.join(BASE, "../../src/lib/assets/figures")
METADATA_CSV = os.path.join(FIGURES_DIR, "metadata.csv")
OUTPUT_CSV   = os.path.join(BASE, "census_features.csv")

STATES = [
    "gujarat", "rajasthan", "uttar pradesh", "maharashtra",
    "madhya pradesh", "karnataka", "west bengal", "tamil nadu",
    "kerala", "andhra pradesh", "punjab", "haryana", "orissa", "assam",
]

# ── 1. classical cv feature extraction ───────────────────────────────────────
def extract_classical_features(img_path):
    try:
        img_color = np.array(Image.open(img_path))
    except Exception:
        return None

    # Convert to grayscale float [0, 1]
    if img_color.ndim == 3:
        img = rgb2gray(img_color)  # returns float64 [0, 1]
    else:
        img = img_color.astype(np.float64) / 255.0

    h, w = img.shape
    total = max(h * w, 1)

    # Binarization via Otsu's threshold (standard foreground/background split)
    otsu_thresh = threshold_otsu(img)
    ink_mask = img < otsu_thresh
    ink_density = float(ink_mask.mean())

    # Contrast: standard normalized intensity range
    contrast_range = float(np.ptp(img))

    # Edge density via Sobel magnitude
    sx = sobel_h(img)
    sy = sobel_v(img)
    mag = np.hypot(sx, sy)
    edge_density = float(mag.mean())

    # Visual entropy (standard Shannon entropy of the image)
    visual_entropy = float(shannon_entropy(img))

    # Orientation entropy from gradient angles (above-mean magnitude pixels)
    mask = mag > mag.mean()
    if mask.sum() > 0:
        angles = np.degrees(np.arctan2(sy[mask], sx[mask])) % 180
        angle_hist = np.histogram(angles, bins=36, range=(0, 180))[0].astype(float)
        angle_hist /= max(angle_hist.sum(), 1)
        orient_entropy = float(scipy_entropy(angle_hist + 1e-10))
    else:
        orient_entropy = 0.0

    # Stroke width via distance transform on Otsu-thresholded ink
    ink_binary = ink_mask.astype(np.uint8)
    dist_transform = distance_transform_edt(ink_binary)
    if ink_binary.sum() > 0:
        stroke_width_mean = float(dist_transform[ink_binary > 0].mean())
        stroke_width_var  = float(dist_transform[ink_binary > 0].var())
    else:
        stroke_width_mean = 0.0
        stroke_width_var  = 0.0

    # Fragmentation: connected component count normalized by area
    labeled, num_labels = label(ink_binary, return_num=True)
    fragmentation = float(num_labels / total)

    # Texture variance (Laplacian)
    texture_variance = float(laplace(img).var())

    # Background brightness (median of border pixels, for downstream use)
    border_width = max(1, int(min(h, w) * 0.05))
    border_pixels = np.concatenate([
        img[:border_width, :].ravel(), img[-border_width:, :].ravel(),
        img[:, :border_width].ravel(), img[:, -border_width:].ravel()
    ])
    bg_brightness = float(np.median(border_pixels) * 255)  # scale to 0-255 for is_clean_scan

    return {
        "bg_brightness": round(bg_brightness, 2), "width": w, "height": h,
        "aspect_ratio": round(w / h, 4),
        "ink_density": round(ink_density, 4), "contrast_range": round(contrast_range, 4),
        "edge_density": round(edge_density, 6), "visual_entropy": round(visual_entropy, 4),
        "orient_entropy": round(orient_entropy, 4), "stroke_width_mean": round(stroke_width_mean, 4),
        "stroke_width_var": round(stroke_width_var, 4), "fragmentation": round(fragmentation, 6),
        "texture_variance": round(texture_variance, 4),
    }

# ── main pipeline ────────────────────────────────────────────────────────────
def main():
    print("1. Loading metadata...")
    metadata = pd.read_csv(METADATA_CSV)
    metadata["year"] = metadata["folder_id"].str.extract(r"_(\d{4})_").astype(str)
    excluded = set(zip(metadata.loc[metadata["remove"] == True, "folder_id"], metadata.loc[metadata["remove"] == True, "filename"]))

    rows = []
    print("2. Extracting Classical CV Features...")
    for folder_name in tqdm(os.listdir(FIGURES_DIR)):
        images_dir = os.path.join(FIGURES_DIR, folder_name, "images")
        if not os.path.isdir(images_dir):
            continue
        for filename in os.listdir(images_dir):
            if not filename.endswith((".png", ".jpg", ".jpeg")) or (folder_name, filename) in excluded:
                continue

            img_path = os.path.join(images_dir, filename)
            feats = extract_classical_features(img_path)
            if feats:
                feats["folder_id"] = folder_name
                feats["filename"] = filename
                feats["path"] = img_path
                rows.append(feats)

    df = pd.DataFrame(rows)

    # Merge metadata
    meta_cols = metadata[["folder_id", "filename", "category", "tags", "year"]].copy()
    df = df.merge(meta_cols, on=["folder_id", "filename"], how="left")

    # State mapping
    df["tags_lower"] = df["tags"].fillna("").str.lower()
    df['primary_state'] = np.nan
    df['primary_state'] = df['primary_state'].astype(object)

    for state in STATES:
        mask = df["tags_lower"].str.contains(state)
        df[f"state_{state.replace(' ', '_')}"] = mask
        # Set primary state if not already set
        df.loc[mask & df['primary_state'].isna(), 'primary_state'] = state.title()

    df['primary_state'] = df['primary_state'].fillna("Unknown")
    df.drop(columns=["tags_lower"], inplace=True)

    # Deep Embeddings
    print("3. Extracting Deep ResNet50 Embeddings...")
    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    model = models.resnet50(weights=models.ResNet50_Weights.DEFAULT)
    model = torch.nn.Sequential(*(list(model.children())[:-1])).to(device).eval()

    preprocess = transforms.Compose([
        transforms.Resize(256), transforms.CenterCrop(224), transforms.ToTensor(),
        transforms.Normalize(mean=[0.485, 0.456, 0.406], std=[0.229, 0.224, 0.225])
    ])

    embeddings = []
    valid_indices = []

    with torch.no_grad():
        for idx, row in tqdm(df.iterrows(), total=len(df)):
            try:
                img = Image.open(row["path"]).convert('RGB')
                img_tensor = preprocess(img).unsqueeze(0).to(device)
                features = model(img_tensor).squeeze().cpu().numpy()
                embeddings.append(features)
                valid_indices.append(idx)
            except Exception as e:
                pass

    df_embedded = df.iloc[valid_indices].copy()
    embeddings_array = np.vstack(embeddings)

    print("4. Running UMAP Dimensionality Reduction...")
    reducer = umap.UMAP(n_neighbors=15, min_dist=0.1, metric='cosine', random_state=42)
    embedding_2d = reducer.fit_transform(embeddings_array)

    df_embedded['umap_x'] = embedding_2d[:, 0]
    df_embedded['umap_y'] = embedding_2d[:, 1]

    # ── 5. Enrichment columns ────────────────────────────────────────────────
    print("5. Adding enrichment columns...")

    # 5a. Primary topic from tags
    TOPIC_KEYWORDS = {
        "literacy":       ["literacy", "literate", "education"],
        "sex ratio":      ["sex ratio"],
        "religion":       ["religion", "religious"],
        "population":     ["population growth", "population density", "population distribution"],
        "employment":     ["employment", "workers", "workforce", "labour", "labor", "occupation"],
        "urbanization":   ["urban", "rural", "town", "village", "urbanization"],
        "age/demographics": ["age distribution", "age group", "pyramid", "dependency ratio", "marital status", "fertility"],
        "migration":      ["migration", "migrant"],
        "geography":      ["map", "administrative divisions", "district boundaries"],
        "caste/tribe":    ["scheduled caste", "scheduled tribe", "caste", "tribe"],
    }

    def classify_topic(tags_str):
        if pd.isna(tags_str):
            return "other"
        tags_lower = tags_str.lower()
        for topic, keywords in TOPIC_KEYWORDS.items():
            for kw in keywords:
                if kw in tags_lower:
                    return topic
        return "other"

    df_embedded["primary_topic"] = df_embedded["tags"].apply(classify_topic)

    # 5b. Scan quality flag
    df_embedded["is_clean_scan"] = df_embedded["bg_brightness"] >= 250

    # 5c. Hand-craftedness score (composite, robustly scaled)
    craft_features = ["stroke_width_var", "fragmentation", "orient_entropy"]

    # Use RobustScaler on clean scans to learn normalization, then apply to all
    clean_mask = df_embedded["is_clean_scan"]
    scaler = RobustScaler(quantile_range=(2, 98))
    scaler.fit(df_embedded.loc[clean_mask, craft_features])
    scaled = scaler.transform(df_embedded[craft_features])
    scaled = np.clip(scaled, 0, 1)

    df_embedded["handcraft_score"] = scaled.mean(axis=1)

    topic_counts = df_embedded["primary_topic"].value_counts()
    print(f"   Topics: {topic_counts.to_dict()}")
    print(f"   Clean scans: {df_embedded['is_clean_scan'].sum()} / {len(df_embedded)}")
    print(f"   Handcraft score: min={df_embedded['handcraft_score'].min():.3f}, "
          f"median={df_embedded['handcraft_score'].median():.3f}, "
          f"max={df_embedded['handcraft_score'].max():.3f}")

    # Drop temp path
    df_embedded.drop(columns=["path"], inplace=True)

    df_embedded.to_csv(OUTPUT_CSV, index=False)
    print(f"Saved completed feature set to {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
