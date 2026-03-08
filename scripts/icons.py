import os
import pandas as pd
import subprocess

# Load your CSV
df = pd.read_csv('src/lib/assets/figures/metadata.csv')

# Create output directory
output_dir = 'src/lib/assets/category-icons'
os.makedirs(output_dir, exist_ok=True)

# --- BLACKLIST TUNING ---
# Add filenames here if they look bad as icons
BLACKLIST_FILES = [
    "page_0083_fig_01.png",
    "page_0049_fig_01.png",
    "page_0003_fig_01.png",
    "page_0001_fig_01.png",
    "page_0051_fig_01.png",
    "page_0137_fig_01.png",
    "page_0035_fig_01.png",
    "page_0066_fig_01.png",
    "page_0015_fig_01.png"
]

# Add folder IDs here if a specific book's scans are consistently poor
BLACKLIST_FOLDERS = []

def get_interest_score(path):
    try:
        result = subprocess.run(
            ["magick", "identify", "-format", "%[standard-deviation]", path],
            capture_output=True, text=True
        )
        return float(result.stdout.strip())
    except:
        return 0

categories = df['category'].unique()

print(f"{'CATEGORY':<25} | {'WINNING FILENAME':<25} | {'SCORE':<10}")
print("-" * 65)

for category in categories:
    cat_df = df[df['category'] == category]

    best_file = None
    best_filename = None
    max_score = -1

    # Filter out blacklisted items before scoring
    filtered_df = cat_df[
        (~cat_df['filename'].isin(BLACKLIST_FILES)) &
        (~cat_df['folder_id'].isin(BLACKLIST_FOLDERS))
    ]

    for _, row in filtered_df.iterrows():
        input_path = f"src/lib/assets/figures/{row['folder_id']}/images/{row['filename']}"

        if os.path.exists(input_path):
            score = get_interest_score(input_path)
            if score > max_score:
                max_score = score
                best_file = input_path
                best_filename = row['filename']

    if best_file:
        print(f"{category:<25} | {best_filename:<25} | {max_score:<10.2f}")

        category_name = category.replace(" ", "_").lower()
        output_path = f"{output_dir}/{category_name}.png"

        # -trim removes white borders
        # -shave removes the potential 1px border artifacts from the scan
        subprocess.run([
            "magick", best_file,
            "-trim",
            "-shave", "2x2",
            "-gravity", "center",
            "-thumbnail", "300x300^",
            "-extent", "300x300",
            output_path
        ])
