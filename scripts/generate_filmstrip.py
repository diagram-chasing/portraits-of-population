#!/usr/bin/env python3
"""
Generate an annotated filmstrip contact-sheet from a video.

Usage
-----
python scripts/generate_filmstrip.py [options]

Examples
--------
# Default (36 even frames, 140 px tall, highlight pages 64, 73, 672):
python scripts/generate_filmstrip.py

# Larger, more frames:
python scripts/generate_filmstrip.py --frames 48 --height 160

# Different pages to highlight:
python scripts/generate_filmstrip.py --pages "64,73,672"
"""

import argparse
import json
import os
import subprocess
import tempfile
from pathlib import Path

from PIL import Image, ImageDraw

# ── Defaults ──────────────────────────────────────────────────────────────────

REPO_ROOT = Path(__file__).parent.parent
DEFAULT_INPUT  = REPO_ROOT / "src/lib/assets/images/pdf-animation-web.mp4"
DEFAULT_OUTPUT = REPO_ROOT / "src/lib/assets/images/filmstrip.jpg"
DEFAULT_FRAMES         = 36
DEFAULT_HEIGHT         = 140   # px — thumbnail height
DEFAULT_ANNOT_HEIGHT   = 0     # annotations are rendered in the component as HTML
DEFAULT_PAGES          = "64,73,672"
JPEG_QUALITY           = 84

# Approximately --chart-1 from the design system
TICK_COLOR  = (196, 98, 60)   # orange-red
FRAME_COLOR = (80, 80, 80)    # subtle gray for regular frame dividers


# ── Helpers ───────────────────────────────────────────────────────────────────

def get_duration(video: Path) -> float:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-show_entries", "format=duration",
            "-of", "default=noprint_wrappers=1:nokey=1",
            str(video),
        ],
        capture_output=True, text=True, check=True,
    )
    return float(result.stdout.strip())


def get_total_frames(video: Path) -> int:
    result = subprocess.run(
        [
            "ffprobe", "-v", "error",
            "-select_streams", "v:0",
            "-count_packets",
            "-show_entries", "stream=nb_read_packets",
            "-of", "csv=p=0",
            str(video),
        ],
        capture_output=True, text=True, check=True,
    )
    return int(result.stdout.strip())


def extract_frame(video: Path, timestamp: float, dest: Path, height: int) -> bool:
    """Seek to `timestamp` and write one scaled JPEG. Returns True on success."""
    result = subprocess.run(
        [
            "ffmpeg", "-y",
            "-ss", f"{timestamp:.6f}",
            "-i", str(video),
            "-frames:v", "1",
            "-vf", f"scale=-1:{height}",
            str(dest),
        ],
        capture_output=True,
    )
    return result.returncode == 0 and dest.exists()


def pages_to_keyframes(
    pages: list[int], total_frames: int, duration: float
) -> list[dict]:
    """Convert page numbers to {page, t} dicts. Pages are 1-indexed."""
    spf = duration / total_frames  # seconds per frame
    result = []
    for p in pages:
        t = round((p - 1) * spf, 4)
        if 0 <= t < duration:
            result.append({"page": p, "t": t})
    return sorted(result, key=lambda x: x["t"])


def build_timestamps(
    duration: float,
    n_frames: int,
    keyframe_ts: list[float],
) -> tuple[list[float], set[float]]:
    """
    Returns (all_timestamps_sorted, keyframe_set).
    keyframe_set contains the timestamps that should be annotated.
    """
    even = [round(i / n_frames * duration, 4) for i in range(n_frames)]
    kf_set = set(round(t, 4) for t in keyframe_ts)
    all_ts = sorted(set(even) | kf_set)
    # clamp
    all_ts = [t for t in all_ts if 0 <= t < duration]
    kf_set = {t for t in kf_set if 0 <= t < duration}
    return all_ts, kf_set


def stitch(
    frame_paths: list[Path],
    frame_timestamps: list[float],
    duration: float,
    output: Path,
    thumb_height: int,
    annot_height: int,
    keyframe_set: set[float],
    quality: int,
) -> tuple[int, int, int]:
    images = []
    for p in frame_paths:
        try:
            img = Image.open(p).convert("RGB")
            if img.height != thumb_height:
                w = round(img.width * thumb_height / img.height)
                img = img.resize((w, thumb_height), Image.LANCZOS)
            images.append(img)
        except Exception as e:
            print(f"  ⚠  skipping {p.name}: {e}")

    if not images:
        raise RuntimeError("No frames captured — aborting.")

    total_w = sum(im.width for im in images)
    total_h = thumb_height + annot_height

    strip = Image.new("RGB", (total_w, total_h), (18, 18, 18))

    # Paste thumbnails
    x = 0
    for im in images:
        strip.paste(im, (x, 0))
        x += im.width

    # ── Annotation bar ────────────────────────────────────────────────────────
    draw = ImageDraw.Draw(strip)
    ann_y0 = thumb_height

    # Faint horizontal baseline
    draw.line([(0, ann_y0), (total_w, ann_y0)], fill=(50, 50, 50), width=1)

    # Tick mark at each frame boundary (subtle)
    running_x = 0
    for im in images:
        if running_x > 0:
            draw.line(
                [(running_x, ann_y0 + 1), (running_x, ann_y0 + annot_height // 3)],
                fill=FRAME_COLOR, width=1,
            )
        running_x += im.width

    # Prominent tick at each keyframe (proportional to time, not frame index)
    for t in keyframe_set:
        kx = int(t / duration * total_w)
        draw.line(
            [(kx, ann_y0 + 1), (kx, ann_y0 + annot_height - 2)],
            fill=TICK_COLOR, width=2,
        )
        # Small diamond marker at top of tick
        draw.polygon(
            [(kx - 3, ann_y0 + 1), (kx, ann_y0 + 6), (kx + 3, ann_y0 + 1)],
            fill=TICK_COLOR,
        )

    output.parent.mkdir(parents=True, exist_ok=True)
    strip.save(str(output), "JPEG", quality=quality)
    return total_w, total_h, len(images)


# ── Main ──────────────────────────────────────────────────────────────────────

def main():
    parser = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("--input",           type=Path,  default=DEFAULT_INPUT)
    parser.add_argument("--output",          type=Path,  default=DEFAULT_OUTPUT)
    parser.add_argument("--frames",          type=int,   default=DEFAULT_FRAMES,
                        help="Evenly-spaced frames (default: %(default)s)")
    parser.add_argument("--height",          type=int,   default=DEFAULT_HEIGHT,
                        help="Thumbnail height px (default: %(default)s)")
    parser.add_argument("--annot-height",    type=int,   default=DEFAULT_ANNOT_HEIGHT,
                        help="Annotation bar height px (default: %(default)s)")
    parser.add_argument("--pages",           type=str,   default=DEFAULT_PAGES,
                        help="Page numbers to highlight, e.g. '64,73,672'")
    parser.add_argument("--quality",         type=int,   default=JPEG_QUALITY)
    args = parser.parse_args()

    page_numbers = [int(p.strip()) for p in args.pages.split(",") if p.strip()]

    print(f"📹  {args.input.name}")
    duration = get_duration(args.input)
    total_frames = get_total_frames(args.input)
    print(f"    duration       : {duration:.2f}s")
    print(f"    total frames   : {total_frames} (≈ {total_frames} pages)")

    keyframes = pages_to_keyframes(page_numbers, total_frames, duration)
    keyframe_ts = [kf["t"] for kf in keyframes]

    print(f"    highlighted    : pages {page_numbers}")
    for kf in keyframes:
        print(f"      p.{kf['page']} → t={kf['t']:.2f}s")

    all_timestamps, kf_set = build_timestamps(duration, args.frames, keyframe_ts)
    print(f"    strip frames   : {len(all_timestamps)}")

    # Save metadata alongside image for reference
    meta_path = args.output.with_suffix(".json")
    meta = {
        "duration": duration,
        "total_frames": total_frames,
        "keyframes": keyframes,
    }
    meta_path.write_text(json.dumps(meta, indent=2))

    with tempfile.TemporaryDirectory() as tmpdir:
        tmp = Path(tmpdir)
        frame_paths: list[Path] = []
        frame_timestamps: list[float] = []

        for i, t in enumerate(all_timestamps):
            dest = tmp / f"frame_{i:04d}.jpg"
            ok = extract_frame(args.input, t, dest, args.height)
            status = "✓" if ok else "✗"
            print(f"  [{i+1:>3}/{len(all_timestamps)}]  {status}  t={t:.2f}s", end="\r")
            if ok:
                frame_paths.append(dest)
                frame_timestamps.append(t)

        print()
        w, h, n = stitch(
            frame_paths, frame_timestamps, duration,
            args.output, args.height, args.annot_height,
            kf_set, args.quality,
        )

    size_kb = args.output.stat().st_size // 1024
    print(f"\n✅  {args.output.relative_to(REPO_ROOT)}  ({w}×{h}px, {n} frames, {size_kb} KB)")
    print(f"    {meta_path.relative_to(REPO_ROOT)}  (keyframe metadata)")


if __name__ == "__main__":
    main()
