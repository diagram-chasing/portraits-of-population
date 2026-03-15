#!/usr/bin/env python3
"""
Figure Editor
  pip install fastapi uvicorn pillow
  python tools/figure-editor.py

Then open http://localhost:8765

Keyboard shortcuts (when not in a text field):
  Arrow keys / j/k  — navigate figures
  [ / ]             — rotate 90° CCW / CW
  c                 — enter crop mode (Escape to cancel, Enter to apply)
  s                 — save metadata
  x                 — toggle remove flag
"""

import csv
import io
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse, HTMLResponse, Response
from PIL import Image
from pydantic import BaseModel

FIGURES_DIR = Path(__file__).parent.parent / "src/lib/assets/figures"
METADATA_CSV = Path(__file__).parent.parent / "src/lib/data/metadata.csv"

app = FastAPI()


def read_csv():
    rows = []
    with open(METADATA_CSV, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames)
        for row in reader:
            rows.append(dict(row))
    # Migrate: add remove column if absent
    if "remove" not in fieldnames:
        fieldnames.append("remove")
        for row in rows:
            row.setdefault("remove", "")
    return rows, fieldnames


def write_csv(rows, fieldnames):
    with open(METADATA_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames, quoting=csv.QUOTE_MINIMAL)
        writer.writeheader()
        writer.writerows(rows)


@app.get("/api/figures")
def get_figures():
    rows, _ = read_csv()
    return rows


@app.get("/api/image/{folder_id}/{filename}")
def get_image(folder_id: str, filename: str):
    path = FIGURES_DIR / folder_id / "images" / filename
    if not path.exists():
        raise HTTPException(404, "Image not found")
    return FileResponse(str(path))


class MetadataUpdate(BaseModel):
    title: str
    category: str
    description: str
    tags: str
    remove: str = ""


@app.put("/api/figures/{row_id}")
def update_figure(row_id: str, update: MetadataUpdate):
    rows, fieldnames = read_csv()
    for row in rows:
        if row["id"] == row_id:
            row["title"] = update.title
            row["category"] = update.category
            row["description"] = update.description
            row["tags"] = update.tags
            row["remove"] = update.remove
            write_csv(rows, fieldnames)
            return {"ok": True}
    raise HTTPException(404, f"Row {row_id} not found")


class FlagRequest(BaseModel):
    remove: bool


@app.post("/api/flag/{row_id}")
def flag_figure(row_id: str, req: FlagRequest):
    rows, fieldnames = read_csv()
    for row in rows:
        if row["id"] == row_id:
            row["remove"] = "true" if req.remove else ""
            write_csv(rows, fieldnames)
            return {"ok": True}
    raise HTTPException(404, f"Row {row_id} not found")


class RotateRequest(BaseModel):
    degrees: int  # clockwise: 90, 180, 270


@app.post("/api/rotate/{folder_id}/{filename}")
def rotate_image(folder_id: str, filename: str, req: RotateRequest):
    path = FIGURES_DIR / folder_id / "images" / filename
    if not path.exists():
        raise HTTPException(404, "Image not found")
    with Image.open(path) as img:
        # Pillow rotates CCW; negate for CW. expand=True handles non-square images.
        rotated = img.rotate(-req.degrees, expand=True, resample=Image.BICUBIC)
        rotated.save(path)
    return {"ok": True}


class CropRequest(BaseModel):
    x: int
    y: int
    width: int
    height: int


@app.post("/api/crop/{folder_id}/{filename}")
def crop_image(folder_id: str, filename: str, req: CropRequest):
    path = FIGURES_DIR / folder_id / "images" / filename
    if not path.exists():
        raise HTTPException(404, "Image not found")
    with Image.open(path) as img:
        box = (req.x, req.y, req.x + req.width, req.y + req.height)
        # Clamp to image bounds
        box = (
            max(0, box[0]), max(0, box[1]),
            min(img.width, box[2]), min(img.height, box[3]),
        )
        if box[2] - box[0] < 1 or box[3] - box[1] < 1:
            raise HTTPException(400, "Crop region too small")
        cropped = img.crop(box)
        cropped.save(path)
    return {"ok": True}


HTML = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Figure Editor</title>
<style>
* { box-sizing: border-box; margin: 0; padding: 0; }

body {
  font-family: system-ui, -apple-system, sans-serif;
  display: flex;
  height: 100vh;
  overflow: hidden;
  background: #0d0d0d;
  color: #d4d4d4;
}

/* ── Sidebar ── */
#sidebar {
  width: 260px;
  min-width: 260px;
  display: flex;
  flex-direction: column;
  border-right: 1px solid #222;
  background: #111;
}

#sidebar-header {
  padding: 10px 14px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #555;
  border-bottom: 1px solid #1e1e1e;
  flex-shrink: 0;
}

#filter-wrap {
  padding: 8px 10px;
  border-bottom: 1px solid #1e1e1e;
  flex-shrink: 0;
}

#filter-input {
  width: 100%;
  background: #181818;
  border: 1px solid #2a2a2a;
  border-radius: 4px;
  color: #bbb;
  font-size: 12px;
  padding: 5px 8px;
  font-family: inherit;
}
#filter-input::placeholder { color: #444; }
#filter-input:focus { outline: none; border-color: #3a6090; }

#figure-list { overflow-y: auto; flex: 1; }

.figure-item {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 7px 10px;
  cursor: pointer;
  border-bottom: 1px solid #181818;
  transition: background 0.08s;
}
.figure-item:hover { background: #181818; }
.figure-item.active { background: #1c2a3a; border-left: 2px solid #3a6090; }
.figure-item.flagged { background: #1c1010; }
.figure-item.flagged:hover { background: #221414; }
.figure-item.flagged.active { background: #2a1515; border-left: 2px solid #903a3a; }

.remove-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: #c04040;
  flex-shrink: 0;
  display: none;
}
.flagged .remove-dot { display: block; }

.figure-thumb {
  width: 44px;
  height: 44px;
  object-fit: cover;
  border-radius: 3px;
  background: #222;
  flex-shrink: 0;
}

.figure-meta { overflow: hidden; min-width: 0; }
.figure-folder { font-size: 9px; color: #484848; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.figure-file   { font-size: 10px; color: #666; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.figure-title  { font-size: 11px; color: #aaa; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }

/* ── Main ── */
#main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

#image-area {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  background: #090909;
  position: relative;
}

#main-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  display: none;
  user-select: none;
  -webkit-user-drag: none;
}

#empty-state { color: #333; font-size: 13px; user-select: none; }

#remove-overlay {
  display: none;
  position: absolute;
  inset: 0;
  pointer-events: none;
  border: 3px solid #903030;
  background: rgba(120, 20, 20, 0.12);
}
#remove-overlay::after {
  content: "FLAGGED FOR REMOVAL";
  position: absolute;
  top: 10px;
  right: 12px;
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.12em;
  color: #e06060;
  background: rgba(0,0,0,0.7);
  padding: 3px 7px;
  border-radius: 3px;
}

/* ── Crop overlay ── */
#crop-overlay {
  display: none;
  position: absolute;
  inset: 0;
  cursor: crosshair;
  z-index: 10;
}
#crop-overlay.active { display: block; }

#crop-selection {
  position: absolute;
  border: 1px solid #4a9eff;
  display: none;
  pointer-events: none;
  /* dark scrim outside the selection via box-shadow */
  box-shadow: 0 0 0 9999px rgba(0, 0, 0, 0.55);
}
#crop-selection::after {
  /* rule-of-thirds grid */
  content: '';
  position: absolute;
  inset: 0;
  background-image:
    linear-gradient(to right,  rgba(255,255,255,0.12) 1px, transparent 1px),
    linear-gradient(to right,  rgba(255,255,255,0.12) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(255,255,255,0.12) 1px, transparent 1px),
    linear-gradient(to bottom, rgba(255,255,255,0.12) 1px, transparent 1px);
  background-size: 33.33% 100%, 66.66% 100%, 100% 33.33%, 100% 66.66%;
}

#crop-hint {
  position: absolute;
  bottom: 10px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 11px;
  color: #888;
  background: rgba(0,0,0,0.7);
  padding: 4px 10px;
  border-radius: 4px;
  pointer-events: none;
  white-space: nowrap;
}

.spinner {
  display: none;
  width: 28px;
  height: 28px;
  border: 3px solid #222;
  border-top-color: #3a6090;
  border-radius: 50%;
  animation: spin 0.7s linear infinite;
}
@keyframes spin { to { transform: rotate(360deg); } }

/* ── Toolbar ── */
#toolbar {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 14px;
  border-top: 1px solid #1e1e1e;
  background: #111;
  flex-shrink: 0;
}

.toolbar-label { font-size: 10px; color: #555; font-weight: 600; letter-spacing: 0.08em; text-transform: uppercase; }

.btn {
  padding: 4px 11px;
  background: #1e1e1e;
  border: 1px solid #2e2e2e;
  color: #bbb;
  border-radius: 4px;
  cursor: pointer;
  font-size: 12px;
  font-family: inherit;
  transition: background 0.08s, border-color 0.08s;
  white-space: nowrap;
}
.btn:hover { background: #282828; border-color: #3e3e3e; }
.btn:active { background: #333; }

.btn-primary { background: #1a3d6a; border-color: #2a5a9a; color: #9ac4ee; }
.btn-primary:hover { background: #24528a; }
.btn-saved   { background: #1a3d24; border-color: #2a6a38; color: #7ec990; }
.btn-remove  { color: #c06060; border-color: #3a2020; }
.btn-remove:hover { background: #2a1818; border-color: #6a3030; color: #e08080; }
.btn-remove.on { background: #3a1515; border-color: #903030; color: #e07070; }
.btn-crop { color: #c09040; border-color: #3a2e10; }
.btn-crop:hover { background: #2a2010; border-color: #6a5020; color: #e0b060; }
.btn-crop.on { background: #2a2010; border-color: #8a6820; color: #f0c060; }
.btn-crop-apply { background: #1a3d24; border-color: #2a6a38; color: #7ec990; display: none; }
.btn-crop-apply:hover { background: #22522e; }
.btn-crop-cancel { color: #888; display: none; }

.sep { width: 1px; height: 18px; background: #2a2a2a; margin: 0 2px; }
.spacer { flex: 1; }

#nav-counter { font-size: 11px; color: #444; min-width: 50px; text-align: center; }

/* ── Fine-rotate bar ── */
#fine-rotate-bar {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 14px;
  border-top: 1px solid #1e1e1e;
  background: #0e0e0e;
  flex-shrink: 0;
}
#fine-rotate-bar .toolbar-label { min-width: 70px; }
#fine-slider {
  flex: 1;
  accent-color: #3a6090;
  cursor: pointer;
}
#fine-angle-display {
  font-size: 11px;
  color: #888;
  min-width: 42px;
  text-align: right;
  font-variant-numeric: tabular-nums;
}
#fine-apply-btn { padding: 4px 14px; }
#fine-reset-btn { padding: 4px 10px; color: #555; }

/* ── Metadata panel ── */
#metadata-panel {
  padding: 14px 16px;
  overflow-y: auto;
  max-height: 240px;
  background: #0e0e0e;
  border-top: 1px solid #1e1e1e;
  flex-shrink: 0;
}

.field-row { display: flex; gap: 12px; margin-bottom: 10px; }
.field-group { display: flex; flex-direction: column; gap: 4px; flex: 1; min-width: 0; }
.field-label {
  font-size: 9px;
  font-weight: 700;
  letter-spacing: 0.1em;
  text-transform: uppercase;
  color: #484848;
}
.field-input, .field-textarea {
  background: #161616;
  border: 1px solid #242424;
  border-radius: 4px;
  color: #ccc;
  font-size: 12px;
  padding: 5px 8px;
  font-family: inherit;
  width: 100%;
  transition: border-color 0.1s;
}
.field-input:focus, .field-textarea:focus { outline: none; border-color: #3a6090; }
.field-textarea { resize: vertical; min-height: 52px; line-height: 1.4; }

#meta-footer {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 4px;
}
#save-btn { padding: 5px 20px; }
#status-msg { font-size: 11px; color: #555; }
</style>
</head>
<body>

<div id="sidebar">
  <div id="sidebar-header">Figures &nbsp;<span id="count" style="color:#3a6090">0</span></div>
  <div id="filter-wrap">
    <input id="filter-input" type="text" placeholder="Filter by title, folder, tag…" />
  </div>
  <div id="figure-list"></div>
</div>

<div id="main">
  <div id="image-area">
    <div id="empty-state">Select a figure</div>
    <div class="spinner" id="spinner"></div>
    <img id="main-image" alt="" />
    <div id="remove-overlay"></div>
    <!-- Crop overlay sits above everything -->
    <div id="crop-overlay">
      <div id="crop-selection"></div>
      <div id="crop-hint">Drag to select crop region · Enter to apply · Esc to cancel</div>
    </div>
  </div>

  <div id="toolbar">
    <span class="toolbar-label">Rotate</span>
    <button class="btn" onclick="rotate(90)"  title="[ key">↻ 90°</button>
    <button class="btn" onclick="rotate(-90)" title="] key">↺ 90°</button>
    <button class="btn" onclick="rotate(180)">↕ 180°</button>
    <div class="sep"></div>
    <button class="btn btn-crop" id="crop-btn" onclick="toggleCropMode()" title="c key">✂ Crop</button>
    <button class="btn btn-crop-apply" id="crop-apply-btn" onclick="applyCrop()">✓ Apply Crop</button>
    <button class="btn btn-crop-cancel" id="crop-cancel-btn" onclick="exitCropMode()">✕</button>
    <div class="sep"></div>
    <button class="btn btn-remove" id="remove-btn" onclick="toggleRemove()" title="x key">⊘ Remove</button>
    <span class="spacer"></span>
    <button class="btn" onclick="navigate(-1)" title="← / k">← Prev</button>
    <span id="nav-counter">—</span>
    <button class="btn" onclick="navigate(1)"  title="→ / j">Next →</button>
  </div>

  <div id="fine-rotate-bar">
    <span class="toolbar-label">Fine Rotate</span>
    <input id="fine-slider" type="range" min="-45" max="45" step="0.5" value="0" oninput="fineSliderMove()" />
    <span id="fine-angle-display">0.0°</span>
    <button class="btn" id="fine-reset-btn" onclick="fineReset()">Reset</button>
    <button class="btn btn-primary" id="fine-apply-btn" onclick="fineApply()">Apply</button>
  </div>

  <div id="metadata-panel">
    <div class="field-row">
      <div class="field-group" style="flex:2">
        <label class="field-label">Title</label>
        <input class="field-input" id="f-title" type="text" />
      </div>
      <div class="field-group" style="flex:1">
        <label class="field-label">Category</label>
        <input class="field-input" id="f-category" type="text" />
      </div>
    </div>
    <div class="field-row">
      <div class="field-group" style="flex:2">
        <label class="field-label">Description</label>
        <textarea class="field-textarea" id="f-description"></textarea>
      </div>
      <div class="field-group" style="flex:1">
        <label class="field-label">Tags (semicolon-separated)</label>
        <textarea class="field-textarea" id="f-tags" style="min-height:52px"></textarea>
      </div>
    </div>
    <div id="meta-footer">
      <button class="btn btn-primary" id="save-btn" onclick="saveMetadata()">Save</button>
      <span id="status-msg"></span>
    </div>
  </div>
</div>

<script>
let figures   = [];
let filtered  = [];
let currentIdx = -1;
let currentFig = null;

async function init() {
  const res = await fetch('/api/figures');
  figures  = await res.json();
  filtered = figures;
  document.getElementById('count').textContent = figures.length;
  renderList();
  if (figures.length) selectFigure(0);
}

/* ─── Render sidebar ─── */
function renderList() {
  const list = document.getElementById('figure-list');
  list.innerHTML = '';
  document.getElementById('count').textContent = filtered.length;

  filtered.forEach((fig, i) => {
    const flagged = fig.remove === 'true';
    const div = document.createElement('div');
    div.className = 'figure-item' +
      (i === currentIdx ? ' active' : '') +
      (flagged ? ' flagged' : '');
    div.dataset.idx = i;

    const dot = document.createElement('div');
    dot.className = 'remove-dot';

    const thumb = document.createElement('img');
    thumb.className = 'figure-thumb';
    thumb.loading = 'lazy';
    thumb.src = `/api/image/${fig.folder_id}/${fig.filename}`;

    const meta = document.createElement('div');
    meta.className = 'figure-meta';
    meta.innerHTML =
      `<div class="figure-folder">${fig.folder_id}</div>` +
      `<div class="figure-file">${fig.filename}</div>` +
      `<div class="figure-title">${fig.title || '(no title)'}</div>`;

    div.appendChild(dot);
    div.appendChild(thumb);
    div.appendChild(meta);
    div.onclick = () => selectFigure(i);
    list.appendChild(div);
  });
}

/* ─── Select a figure ─── */
function selectFigure(idx) {
  exitCropMode();
  currentIdx = idx;
  currentFig = filtered[idx];

  document.querySelectorAll('.figure-item').forEach((el, i) =>
    el.classList.toggle('active', i === idx));

  document.getElementById('nav-counter').textContent =
    `${idx + 1} / ${filtered.length}`;

  // Load image
  const img     = document.getElementById('main-image');
  const spinner = document.getElementById('spinner');
  const empty   = document.getElementById('empty-state');

  img.style.display     = 'none';
  empty.style.display   = 'none';
  spinner.style.display = 'block';

  img.onload = () => { spinner.style.display = 'none'; img.style.display = 'block'; };
  img.onerror = () => {
    spinner.style.display = 'none';
    empty.style.display = 'block';
    empty.textContent = 'Image not found';
  };
  img.src = `/api/image/${currentFig.folder_id}/${currentFig.filename}?t=${Date.now()}`;

  // Fill form
  document.getElementById('f-title').value       = currentFig.title       || '';
  document.getElementById('f-category').value    = currentFig.category    || '';
  document.getElementById('f-description').value = currentFig.description || '';
  document.getElementById('f-tags').value        = currentFig.tags        || '';

  const btn = document.getElementById('save-btn');
  btn.textContent = 'Save';
  btn.className = 'btn btn-primary';
  document.getElementById('status-msg').textContent = '';

  // Sync remove button + overlay
  syncRemoveUI();
}

/* ─── Navigate ─── */
function navigate(dir) {
  const next = currentIdx + dir;
  if (next < 0 || next >= filtered.length) return;
  selectFigure(next);
  document.querySelectorAll('.figure-item')[next]?.scrollIntoView({ block: 'nearest' });
}

/* ─── Remove flag ─── */
function syncRemoveUI() {
  const flagged = currentFig?.remove === 'true';
  const btn = document.getElementById('remove-btn');
  const overlay = document.getElementById('remove-overlay');
  btn.classList.toggle('on', flagged);
  btn.textContent = flagged ? '⊘ Flagged' : '⊘ Remove';
  overlay.style.display = flagged ? 'block' : 'none';
}

async function toggleRemove() {
  if (!currentFig) return;
  const newVal = currentFig.remove !== 'true';
  const r = await fetch(`/api/flag/${currentFig.id}`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ remove: newVal }),
  });
  if (!r.ok) { alert('Failed to update flag'); return; }

  currentFig.remove = newVal ? 'true' : '';
  const master = figures.find(f => f.id === currentFig.id);
  if (master) master.remove = currentFig.remove;

  syncRemoveUI();

  // Update sidebar item class without full re-render
  const item = document.querySelectorAll('.figure-item')[currentIdx];
  if (item) item.classList.toggle('flagged', newVal);
}

/* ─── Rotate ─── */
async function rotate(degrees) {
  if (!currentFig) return;
  const cw = ((degrees % 360) + 360) % 360;
  const r = await fetch(
    `/api/rotate/${currentFig.folder_id}/${currentFig.filename}`,
    { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ degrees: cw }) }
  );
  if (!r.ok) { alert('Rotation failed'); return; }

  const bust = `?t=${Date.now()}`;
  document.getElementById('main-image').src =
    `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
  const thumb = document.querySelectorAll('.figure-item')[currentIdx]?.querySelector('.figure-thumb');
  if (thumb) thumb.src = `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
}

/* ─── Save metadata ─── */
async function saveMetadata() {
  if (!currentFig) return;
  const update = {
    title:       document.getElementById('f-title').value,
    category:    document.getElementById('f-category').value,
    description: document.getElementById('f-description').value,
    tags:        document.getElementById('f-tags').value,
  };

  const btn = document.getElementById('save-btn');
  btn.textContent = 'Saving…';

  const r = await fetch(`/api/figures/${currentFig.id}`, {
    method: 'PUT',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(update),
  });

  if (r.ok) {
    Object.assign(currentFig, update);
    const master = figures.find(f => f.id === currentFig.id);
    if (master) Object.assign(master, update);
    const titleEl = document.querySelectorAll('.figure-item')[currentIdx]?.querySelector('.figure-title');
    if (titleEl) titleEl.textContent = update.title || '(no title)';

    btn.textContent = 'Saved ✓';
    btn.className   = 'btn btn-saved';
    document.getElementById('status-msg').textContent = '';
    setTimeout(() => { btn.textContent = 'Save'; btn.className = 'btn btn-primary'; }, 2000);
  } else {
    btn.textContent = 'Save';
    document.getElementById('status-msg').textContent = 'Error saving!';
  }
}

/* ─── Filter ─── */
document.getElementById('filter-input').addEventListener('input', function () {
  const q = this.value.toLowerCase().trim();
  filtered = q
    ? figures.filter(f =>
        (f.title       || '').toLowerCase().includes(q) ||
        (f.folder_id   || '').toLowerCase().includes(q) ||
        (f.filename    || '').toLowerCase().includes(q) ||
        (f.category    || '').toLowerCase().includes(q) ||
        (f.tags        || '').toLowerCase().includes(q) ||
        (f.description || '').toLowerCase().includes(q))
    : figures;
  currentIdx = 0;
  renderList();
  if (filtered.length) selectFigure(0);
});

/* ─── Crop ─── */
let cropMode = false;
let cropDrag = null;   // { startX, startY } in overlay coords
let cropBox  = null;   // { x, y, w, h } in overlay coords (display pixels)

function toggleCropMode() {
  if (!currentFig) return;
  cropMode ? exitCropMode() : enterCropMode();
}

function enterCropMode() {
  cropMode = true;
  document.getElementById('crop-overlay').classList.add('active');
  document.getElementById('crop-btn').classList.add('on');
  document.getElementById('crop-btn').textContent = '✂ Cropping';
  document.getElementById('remove-overlay').style.display = 'none';
}

function exitCropMode() {
  cropMode = false;
  cropDrag = null;
  cropBox  = null;
  document.getElementById('crop-overlay').classList.remove('active');
  document.getElementById('crop-selection').style.display = 'none';
  document.getElementById('crop-btn').classList.remove('on');
  document.getElementById('crop-btn').textContent = '✂ Crop';
  document.getElementById('crop-apply-btn').style.display = 'none';
  document.getElementById('crop-cancel-btn').style.display = 'none';
  syncRemoveUI();
}

/* Returns the rendered bounds of #main-image within #image-area */
function getImageRect() {
  const img  = document.getElementById('main-image');
  const area = document.getElementById('image-area');
  const areaR = area.getBoundingClientRect();
  const imgR  = img.getBoundingClientRect();
  return {
    left:   imgR.left - areaR.left,
    top:    imgR.top  - areaR.top,
    width:  imgR.width,
    height: imgR.height,
  };
}

const cropOverlay = document.getElementById('crop-overlay');
const cropSel     = document.getElementById('crop-selection');

cropOverlay.addEventListener('mousedown', e => {
  if (!cropMode) return;
  const r = cropOverlay.getBoundingClientRect();
  cropDrag = { startX: e.clientX - r.left, startY: e.clientY - r.top };
  cropBox  = null;
  cropSel.style.display = 'none';
  document.getElementById('crop-apply-btn').style.display = 'none';
  document.getElementById('crop-cancel-btn').style.display = 'none';
  e.preventDefault();
});

document.addEventListener('mousemove', e => {
  if (!cropMode || !cropDrag) return;
  const r = cropOverlay.getBoundingClientRect();
  const curX = e.clientX - r.left;
  const curY = e.clientY - r.top;

  // Constrain to image bounds
  const ir = getImageRect();
  const x1 = Math.max(ir.left, Math.min(cropDrag.startX, curX));
  const y1 = Math.max(ir.top,  Math.min(cropDrag.startY, curY));
  const x2 = Math.min(ir.left + ir.width,  Math.max(cropDrag.startX, curX));
  const y2 = Math.min(ir.top  + ir.height, Math.max(cropDrag.startY, curY));

  cropBox = { x: x1, y: y1, w: x2 - x1, h: y2 - y1 };

  cropSel.style.left    = cropBox.x + 'px';
  cropSel.style.top     = cropBox.y + 'px';
  cropSel.style.width   = cropBox.w + 'px';
  cropSel.style.height  = cropBox.h + 'px';
  cropSel.style.display = 'block';
});

document.addEventListener('mouseup', e => {
  if (!cropMode || !cropDrag) return;
  cropDrag = null;
  if (cropBox && cropBox.w > 4 && cropBox.h > 4) {
    document.getElementById('crop-apply-btn').style.display = 'inline-block';
    document.getElementById('crop-cancel-btn').style.display = 'inline-block';
  }
});

async function applyCrop() {
  if (!currentFig || !cropBox) return;

  const img = document.getElementById('main-image');
  const ir  = getImageRect();

  // Scale from display pixels → actual image pixels
  const scaleX = img.naturalWidth  / ir.width;
  const scaleY = img.naturalHeight / ir.height;

  const x = Math.round((cropBox.x - ir.left) * scaleX);
  const y = Math.round((cropBox.y - ir.top)  * scaleY);
  const w = Math.round(cropBox.w * scaleX);
  const h = Math.round(cropBox.h * scaleY);

  const r = await fetch(
    `/api/crop/${currentFig.folder_id}/${currentFig.filename}`,
    { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ x, y, width: w, height: h }) }
  );
  if (!r.ok) { alert('Crop failed'); return; }

  exitCropMode();

  // Reload image with cache bust
  const bust = `?t=${Date.now()}`;
  img.src = `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
  const thumb = document.querySelectorAll('.figure-item')[currentIdx]?.querySelector('.figure-thumb');
  if (thumb) thumb.src = `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
}

/* ─── Keyboard shortcuts ─── */
document.addEventListener('keydown', e => {
  if (['INPUT', 'TEXTAREA'].includes(e.target.tagName)) {
    if ((e.metaKey || e.ctrlKey) && e.key === 's') { e.preventDefault(); saveMetadata(); }
    return;
  }
  if (cropMode) {
    if (e.key === 'Escape') { exitCropMode(); return; }
    if (e.key === 'Enter' && cropBox) { applyCrop(); return; }
    return; // block other shortcuts while cropping
  }
  if (e.key === 'ArrowRight' || e.key === 'ArrowDown'  || e.key === 'j') navigate(1);
  if (e.key === 'ArrowLeft'  || e.key === 'ArrowUp'    || e.key === 'k') navigate(-1);
  if (e.key === ']') rotate(90);
  if (e.key === '[') rotate(-90);
  if (e.key === 'c') toggleCropMode();
  if (e.key === 's') saveMetadata();
  if (e.key === 'x') toggleRemove();
});

/* ─── Fine rotate (slider) ─── */
function fineSliderMove() {
  const val = parseFloat(document.getElementById('fine-slider').value);
  document.getElementById('fine-angle-display').textContent = val.toFixed(1) + '°';
}

function fineReset() {
  document.getElementById('fine-slider').value = 0;
  fineSliderMove();
}

async function fineApply() {
  if (!currentFig) return;
  const degrees = parseFloat(document.getElementById('fine-slider').value);
  if (degrees === 0) return;

  const r = await fetch(
    `/api/rotate/${currentFig.folder_id}/${currentFig.filename}`,
    { method: 'POST', headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ degrees: ((degrees % 360) + 360) % 360 }) }
  );
  if (!r.ok) { alert('Fine rotation failed'); return; }

  fineReset();

  const bust = `?t=${Date.now()}`;
  document.getElementById('main-image').src =
    `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
  const thumb = document.querySelectorAll('.figure-item')[currentIdx]?.querySelector('.figure-thumb');
  if (thumb) thumb.src = `/api/image/${currentFig.folder_id}/${currentFig.filename}${bust}`;
}

init();
</script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def index():
    return HTML


if __name__ == "__main__":
    import uvicorn
    print(f"\n  Figure Editor → http://localhost:8765\n")
    uvicorn.run(app, host="127.0.0.1", port=8765, log_level="warning")