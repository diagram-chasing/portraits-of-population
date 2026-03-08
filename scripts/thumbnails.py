import os
import subprocess
import random
import shutil

# --- Configuration ---
PDF_DIR = "pdfs"
OUT_DIR = "src/lib/assets/images/thumbnails"
NUM_PAGES = 98
THUMB_WIDTH = 200  # px; height scales proportionally (A4 aspect ~1:1.414)
JPEG_QUALITY = 55
SEED = 453432  # Set to None for a different result each run


def get_page_count(pdf_path):
    result = subprocess.run(["pdfinfo", pdf_path], capture_output=True, text=True)
    for line in result.stdout.split("\n"):
        if line.startswith("Pages:"):
            return int(line.split(":")[1].strip())
    return 0


def extract_thumbnails():
    random.seed(SEED)
    if os.path.exists(OUT_DIR):
        shutil.rmtree(OUT_DIR)
    os.makedirs(OUT_DIR)

    pdfs = sorted(f for f in os.listdir(PDF_DIR) if f.endswith(".pdf"))

    # Build pool of all (pdf_filename, page_number) pairs
    page_pool = []
    for pdf in pdfs:
        count = get_page_count(os.path.join(PDF_DIR, pdf))
        for p in range(1, count + 1):
            page_pool.append((pdf, p))

    print(f"Total pages across {len(pdfs)} PDFs: {len(page_pool)}")

    selected = random.sample(page_pool, min(NUM_PAGES, len(page_pool)))
    selected.sort()

    print(f"Extracting {len(selected)} thumbnails to {OUT_DIR}/")

    errors = []
    for i, (pdf, page) in enumerate(selected):
        stem = pdf.replace(".pdf", "")
        out_prefix = os.path.join(OUT_DIR, f"{stem}_p{page:04d}")

        if os.path.exists(out_prefix + ".jpg"):
            print(f"[{i+1}/{len(selected)}] skip  {os.path.basename(out_prefix)}.jpg")
            continue

        result = subprocess.run(
            [
                "pdftoppm",
                "-f", str(page),
                "-l", str(page),
                "-scale-to-x", str(THUMB_WIDTH),
                "-scale-to-y", "-1",
                "-jpeg",
                "-jpegopt", f"quality={JPEG_QUALITY}",
                "-singlefile",
                os.path.join(PDF_DIR, pdf),
                out_prefix,
            ],
            capture_output=True,
            text=True,
        )

        if result.returncode != 0:
            errors.append((pdf, page, result.stderr.strip()))
            print(f"[{i+1}/{len(selected)}] ERROR {pdf} p{page}: {result.stderr[:80]}")
        else:
            print(f"[{i+1}/{len(selected)}] ok    {os.path.basename(out_prefix)}.jpg")

    print(f"\nDone. {len(selected) - len(errors)} ok, {len(errors)} errors.")
    for pdf, page, err in errors:
        print(f"  {pdf} p{page}: {err}")


if __name__ == "__main__":
    extract_thumbnails()
