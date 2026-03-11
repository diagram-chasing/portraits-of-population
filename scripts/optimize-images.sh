#!/usr/bin/env bash
# Optimize PNG images with rimage oxipng, preserving folder structure.
#
# Usage:
#   npm run optimize -- <src> <dest>
#   npm run optimize -- src/lib/assets/figures src/lib/assets/gallery-figures
#   npm run optimize -- path/to/image.png path/to/output/dir

set -euo pipefail

SRC=${1:?"Usage: optimize-images <src-file-or-dir> <dest-dir>"}
DEST=${2:?"Usage: optimize-images <src-file-or-dir> <dest-dir>"}

RIMAGE=${RIMAGE:-rimage}

if ! command -v "$RIMAGE" &>/dev/null; then
  echo "Error: rimage not found. Install with: cargo install rimage" >&2
  exit 1
fi

optimize_file() {
  local src_file=$1
  local dest_dir=$2
  mkdir -p "$dest_dir"
  "$RIMAGE" oxipng -d "$dest_dir" "$src_file"
}

if [ -f "$SRC" ]; then
  optimize_file "$SRC" "$DEST"
elif [ -d "$SRC" ]; then
  SRC="${SRC%/}"
  DEST="${DEST%/}"
  total=0
  saved=0
  while IFS= read -r -d '' f; do
    rel="${f#$SRC/}"
    dest_dir="$DEST/$(dirname "$rel")"
    echo -n "$rel: "
    output=$("$RIMAGE" oxipng -d "$dest_dir" "$f" 2>&1)
    echo "$output"
    # parse sizes from "Total: X kB > Y kB Z%"
    orig=$(echo "$output" | grep -oE '[0-9]+\.[0-9]+ kB >' | grep -oE '[0-9]+\.[0-9]+' || true)
    new=$(echo "$output" | grep -oE '> [0-9]+\.[0-9]+ kB' | grep -oE '[0-9]+\.[0-9]+' || true)
    if [ -n "$orig" ] && [ -n "$new" ]; then
      total=$(echo "$total + $orig" | bc)
      saved=$(echo "$saved + $orig - $new" | bc)
    fi
  done < <(find "$SRC" -name "*.png" -print0 | sort -z)
  if [ "$(echo "$total > 0" | bc)" = "1" ]; then
    pct=$(echo "scale=1; $saved / $total * 100" | bc)
    echo ""
    echo "Total saved: ${saved} kB of ${total} kB (${pct}%)"
  fi
else
  echo "Error: '$SRC' is not a file or directory" >&2
  exit 1
fi
