"""All-in-one single-file Python web app for Nimesh Jain • Bansal College Anime Memories.

Features:
- Serves the static anime college memories website on http://localhost:8080
- Dynamically scans `assets/bansal-photos/` for real college photos
- Provides `GET /api/photos` to list curated + newly discovered Bansal photos
- Provides `POST /api/upload` to save uploaded photos & captions directly to disk
- Supports importing `.zip` photo bundles via `import_photo_zip()`
"""

from __future__ import annotations

import base64
from functools import partial
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import json
import mimetypes
import os
from pathlib import Path
import re
import time
import zipfile

mimetypes.add_type("image/webp", ".webp")
mimetypes.add_type("image/jpeg", ".jpg")
mimetypes.add_type("text/css", ".css")
mimetypes.add_type("application/javascript", ".js")

ROOT_DIR = Path(__file__).resolve().parent
ASSETS_DIR = ROOT_DIR / "assets"
PHOTOS_DIR = ASSETS_DIR / "bansal-photos"
METADATA_FILE = PHOTOS_DIR / "memories.json"
REACTIONS_FILE = PHOTOS_DIR / "reactions.json"
DELETED_FILE = PHOTOS_DIR / "deleted.json"
IMAGE_EXTS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

CURATED_CAPTIONS: dict[str, dict[str, str]] = {
    "IMG-20261212-WA0022.jpg": {
        "title": "BGI Campus Ground • NSS Session",
        "category": "campus",
        "tagLabel": "BANSAL CAMPUS • KOKTA",
        "caption": "Bansal Group of Institutes (Kokta, Bhopal) lawn gathering in tracksuits on 12 Dec 2026.",
    },
    "IMG-20261217-WA0008.jpg": {
        "title": "Bansal Auditorium Seminar",
        "category": "auditorium",
        "tagLabel": "REAL PHOTO • AUDITORIUM",
        "caption": "Full-house student session inside the Bansal Auditorium in navy blazers and blue shirts.",
    },
    "IMG-20261208-WA0025.jpg": {
        "title": "Fest Night • Main Stage Squad",
        "category": "fest",
        "tagLabel": "FEST NIGHT • BANSAL",
        "caption": "Standing together under the glowing green concert stage lights during college fest night.",
    },
    "IMG-20261208-WA0046.jpg": {
        "title": "Fest Lawn Crew • Candid",
        "category": "fest",
        "tagLabel": "FEST NIGHT • BANSAL",
        "caption": "Sitting on the grass with the squad soaking in the live music and evening vibes.",
    },
    "IMG-20261208-WA0047.jpg": {
        "title": "Fest Lawn Crew • Encore",
        "category": "fest",
        "tagLabel": "FEST NIGHT • BANSAL",
        "caption": "Another classic frame from the same unforgettable Bansal fest night on the ground.",
    },
    "IMG_20250917_173635.jpg": {
        "title": "College Bus Ride Selfie",
        "category": "bus",
        "tagLabel": "BUS MEMORIES • SEP 2025",
        "caption": "Afternoon ride home in Bansal uniform shirts and ties after a long day on campus (17 Sep 2025).",
    },
    "Snapchat-1005369278.jpg": {
        "title": "Bus Squad — My Day",
        "category": "bus",
        "tagLabel": "SNAPCHAT • BUS RIDE",
        "caption": "Packed college bus, smiling faces, and the '- my day' caption capturing everyday college joy.",
    },
}


def import_photo_zip(zip_path: Path, dest_dir: Path = PHOTOS_DIR) -> list[str]:
    """Extract image files from a zip archive safely into `dest_dir`."""
    dest_dir.mkdir(parents=True, exist_ok=True)
    extracted: list[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            name = Path(info.filename).name
            if Path(name).suffix.lower() not in IMAGE_EXTS:
                continue
            target = dest_dir / name
            target.write_bytes(zf.read(info.filename))
            extracted.append(name)
    return extracted


def load_saved_metadata() -> list[dict]:
    """Load user-uploaded photo metadata from `memories.json`."""
    if not METADATA_FILE.exists():
        return []
    try:
        data = json.loads(METADATA_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_metadata(items: list[dict]) -> None:
    """Persist user-uploaded photo metadata to `memories.json`."""
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    METADATA_FILE.write_text(json.dumps(items, indent=2), encoding="utf-8")


def load_reactions() -> dict[str, dict[str, int]]:
    """Load persisted like, hype, and repost counts from `reactions.json`."""
    if not REACTIONS_FILE.exists():
        return {}
    try:
        data = json.loads(REACTIONS_FILE.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (json.JSONDecodeError, OSError):
        return {}


def save_reactions(reactions: dict[str, dict[str, int]]) -> None:
    """Persist reaction counts to `reactions.json`."""
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    REACTIONS_FILE.write_text(json.dumps(reactions, indent=2), encoding="utf-8")


def load_deleted_ids() -> list[str]:
    """Load deleted memory IDs from `deleted.json`."""
    if not DELETED_FILE.exists():
        return []
    try:
        data = json.loads(DELETED_FILE.read_text(encoding="utf-8"))
        return [str(x) for x in data] if isinstance(data, list) else []
    except (json.JSONDecodeError, OSError):
        return []


def save_deleted_ids(ids: list[str]) -> None:
    """Persist deleted memory IDs to `deleted.json`."""
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    DELETED_FILE.write_text(json.dumps(sorted(set(ids)), indent=2), encoding="utf-8")


def build_photo_catalog() -> list[dict]:
    """Return curated + dynamically discovered photos from `assets/bansal-photos/`."""
    PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
    deleted_set = set(load_deleted_ids())
    saved_items = [item for item in load_saved_metadata() if item.get("id") not in deleted_set]
    saved_by_image = {item.get("image"): item for item in saved_items}
    photos: list[dict] = []

    for item in saved_items:
        photos.append(item)

    for path in sorted(PHOTOS_DIR.iterdir()):
        if not path.is_file() or path.suffix.lower() not in IMAGE_EXTS:
            continue
        rel_url = f"assets/bansal-photos/{path.name}"
        if rel_url in saved_by_image:
            continue
        item_id = f"py-{path.stem}"
        if item_id in deleted_set:
            continue

        preset = CURATED_CAPTIONS.get(path.name)
        if preset:
            photos.append(
                {
                    "id": item_id,
                    "title": preset["title"],
                    "category": preset["category"],
                    "tagLabel": preset["tagLabel"],
                    "author": "Nimesh Jain",
                    "image": rel_url,
                    "caption": preset["caption"],
                    "likes": 35,
                    "source": "python-zip",
                }
            )
        else:
            clean_title = re.sub(r"[-_]+", " ", path.stem).strip().title()
            photos.append(
                {
                    "id": f"py-{path.stem}",
                    "title": clean_title or path.name,
                    "category": "custom",
                    "tagLabel": "BANSAL PHOTO • PYTHON",
                    "author": "Nimesh Jain",
                    "image": rel_url,
                    "caption": f"Loaded automatically by Python from {path.name}.",
                    "likes": 12,
                    "source": "python-dir",
                }
            )

    return photos



HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Nimesh Jain • Bansal College Memories (Anime Edition)</title>
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
  <link href="https://fonts.googleapis.com/css2?family=Outfit:wght@500;700;800&family=Plus+Jakarta+Sans:wght@400;500;600;700&family=Zen+Maru+Gothic:wght@500;700&display=swap" rel="stylesheet" />
  <style>
:root {
  --bg-night: #0b0c1d;
  --bg-indigo: #131633;
  --bg-card: rgba(22, 26, 58, 0.72);
  --bg-card-solid: #171b3d;
  --border-glow: rgba(255, 179, 198, 0.24);
  --border-subtle: rgba(255, 255, 255, 0.1);
  --text-main: #f8f7ff;
  --text-muted: #b8bedd;
  --text-dim: #8a92b8;
  --sakura: #ffb3c6;
  --coral: #ff6b8b;
  --amber: #ffb703;
  --cyan: #5eead4;
  --violet: #a78bfa;
  --grad-sunset: linear-gradient(135deg, #ff6b8b 0%, #ffb703 55%, #a78bfa 100%);
  --grad-card: linear-gradient(160deg, rgba(255, 107, 139, 0.12), rgba(94, 234, 212, 0.06));
  --shadow-lg: 0 24px 60px rgba(4, 5, 18, 0.65);
  --radius-lg: 22px;
  --radius-md: 14px;
  --font-display: 'Outfit', 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  --font-body: 'Plus Jakarta Sans', system-ui, -apple-system, sans-serif;
  --font-jp: 'Zen Maru Gothic', 'Noto Sans JP', sans-serif;
}

*,
*::before,
*::after {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

html {
  scroll-behavior: smooth;
  background: var(--bg-night);
  color: var(--text-main);
  font-family: var(--font-body);
}

body {
  min-height: 100vh;
  overflow-x: hidden;
  background:
    radial-gradient(circle at 12% 8%, rgba(255, 107, 139, 0.16), transparent 36%),
    radial-gradient(circle at 86% 18%, rgba(167, 139, 250, 0.18), transparent 40%),
    radial-gradient(circle at 50% 82%, rgba(255, 183, 3, 0.11), transparent 45%),
    var(--bg-night);
  line-height: 1.6;
}

/* Sakura Canvas */
#sakura-canvas {
  position: fixed;
  inset: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
  z-index: 2;
}

/* Subtle anime scanline / film grain overlay */
.film-grain {
  position: fixed;
  inset: 0;
  pointer-events: none;
  z-index: 1;
  opacity: 0.035;
  background-image: radial-gradient(#ffffff 0.75px, transparent 0.75px);
  background-size: 3px 3px;
}

/* Navbar */
.navbar {
  position: sticky;
  top: 0;
  z-index: 40;
  backdrop-filter: blur(18px);
  -webkit-backdrop-filter: blur(18px);
  background: rgba(11, 12, 29, 0.78);
  border-bottom: 1px solid var(--border-subtle);
}

.nav-inner {
  max-width: 1220px;
  margin: 0 auto;
  padding: 0.9rem 1.5rem;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 1rem;
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.75rem;
  text-decoration: none;
  color: var(--text-main);
}

.brand-badge {
  width: 42px;
  height: 42px;
  border-radius: 12px;
  background: var(--grad-sunset);
  display: grid;
  place-items: center;
  font-weight: 800;
  font-size: 1.05rem;
  color: #0b0c1d;
  box-shadow: 0 8px 24px rgba(255, 107, 139, 0.38);
}

.brand-text strong {
  display: block;
  font-family: var(--font-display);
  font-size: 1.05rem;
  letter-spacing: 0.02em;
}

.brand-text span {
  display: block;
  font-size: 0.73rem;
  color: var(--sakura);
  font-family: var(--font-jp);
}

.nav-links {
  display: flex;
  align-items: center;
  gap: 1.4rem;
  list-style: none;
}

.nav-links a {
  text-decoration: none;
  color: var(--text-muted);
  font-size: 0.92rem;
  font-weight: 500;
  transition: color 0.2s ease;
}

.nav-links a:hover {
  color: var(--sakura);
}

.nav-actions {
  display: flex;
  align-items: center;
  gap: 0.65rem;
}

.pill-btn {
  border: 1px solid var(--border-glow);
  background: rgba(255, 179, 198, 0.1);
  color: var(--text-main);
  padding: 0.5rem 0.95rem;
  border-radius: 999px;
  font-size: 0.84rem;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  gap: 0.45rem;
  transition: transform 0.2s ease, background 0.2s ease, border-color 0.2s ease;
}

.pill-btn:hover {
  transform: translateY(-1px);
  background: rgba(255, 179, 198, 0.2);
  border-color: var(--sakura);
}

.pill-btn.active {
  background: var(--grad-sunset);
  color: #0b0c1d;
  border-color: transparent;
}

.btn-primary {
  border: none;
  background: var(--grad-sunset);
  color: #0b0c1d;
  font-weight: 700;
  font-size: 0.95rem;
  padding: 0.85rem 1.5rem;
  border-radius: 999px;
  cursor: pointer;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  box-shadow: 0 12px 32px rgba(255, 107, 139, 0.35);
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 18px 40px rgba(255, 107, 139, 0.48);
}

.btn-secondary {
  border: 1px solid var(--border-glow);
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-main);
  font-weight: 600;
  font-size: 0.95rem;
  padding: 0.85rem 1.45rem;
  border-radius: 999px;
  cursor: pointer;
  text-decoration: none;
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  transition: background 0.2s ease, transform 0.2s ease;
}

.btn-secondary:hover {
  background: rgba(255, 255, 255, 0.13);
  transform: translateY(-2px);
}

/* Main container */
main {
  position: relative;
  z-index: 3;
}

.section {
  max-width: 1220px;
  margin: 0 auto;
  padding: 4.5rem 1.5rem;
}

.section-header {
  display: flex;
  flex-wrap: wrap;
  justify-content: space-between;
  align-items: flex-end;
  gap: 1rem;
  margin-bottom: 2.2rem;
}

.ep-tag {
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
  font-size: 0.78rem;
  font-weight: 700;
  letter-spacing: 0.14em;
  text-transform: uppercase;
  color: var(--amber);
  background: rgba(255, 183, 3, 0.12);
  border: 1px solid rgba(255, 183, 3, 0.28);
  padding: 0.35rem 0.85rem;
  border-radius: 999px;
  margin-bottom: 0.85rem;
}

.section-title {
  font-family: var(--font-display);
  font-size: clamp(1.8rem, 3.2vw, 2.7rem);
  font-weight: 800;
  line-height: 1.15;
}

.section-subtitle {
  color: var(--text-muted);
  max-width: 620px;
  margin-top: 0.6rem;
}

/* Hero Section */
.hero {
  max-width: 1220px;
  margin: 0 auto;
  padding: 2.5rem 1.5rem 4rem;
}

.hero-frame {
  position: relative;
  border-radius: 28px;
  overflow: hidden;
  border: 1px solid var(--border-glow);
  box-shadow: var(--shadow-lg);
  min-height: 540px;
  display: flex;
  align-items: flex-end;
}

.hero-bg {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
  filter: saturate(1.12) contrast(1.03);
  transform: scale(1.02);
  transition: transform 8s ease;
}

.hero-frame:hover .hero-bg {
  transform: scale(1.06);
}

.hero-overlay {
  position: absolute;
  inset: 0;
  background:
    linear-gradient(180deg, rgba(11, 12, 29, 0.2) 0%, rgba(11, 12, 29, 0.58) 52%, rgba(11, 12, 29, 0.94) 100%),
    linear-gradient(90deg, rgba(11, 12, 29, 0.85) 0%, rgba(11, 12, 29, 0.25) 65%, transparent 100%);
}

.hero-top-hud {
  position: absolute;
  top: 1.35rem;
  left: 1.5rem;
  right: 1.5rem;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 0.75rem;
  z-index: 2;
}

.hud-chip {
  background: rgba(11, 12, 29, 0.68);
  backdrop-filter: blur(12px);
  border: 1px solid rgba(255, 255, 255, 0.18);
  padding: 0.42rem 0.9rem;
  border-radius: 999px;
  font-size: 0.8rem;
  color: var(--text-main);
  display: inline-flex;
  align-items: center;
  gap: 0.5rem;
}

.hud-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--cyan);
  box-shadow: 0 0 12px var(--cyan);
  animation: pulse 2s infinite;
}

@keyframes pulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.5; transform: scale(1.25); }
}

.hero-content {
  position: relative;
  z-index: 2;
  padding: 2.8rem;
  max-width: 780px;
}

.hero-jp {
  font-family: var(--font-jp);
  color: var(--sakura);
  font-size: 0.95rem;
  letter-spacing: 0.12em;
  margin-bottom: 0.65rem;
}

.hero-title {
  font-family: var(--font-display);
  font-size: clamp(2.2rem, 4.8vw, 3.8rem);
  font-weight: 800;
  line-height: 1.08;
  margin-bottom: 1rem;
}

.gradient-text {
  background: var(--grad-sunset);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-desc {
  color: #e2e6ff;
  font-size: 1.06rem;
  max-width: 640px;
  margin-bottom: 1.75rem;
}

.hero-cta-row {
  display: flex;
  flex-wrap: wrap;
  gap: 0.9rem;
  align-items: center;
}

.hero-stats {
  display: flex;
  flex-wrap: wrap;
  gap: 1.75rem;
  margin-top: 2rem;
  padding-top: 1.35rem;
  border-top: 1px solid rgba(255, 255, 255, 0.15);
}

.stat-item strong {
  display: block;
  font-size: 1.35rem;
  font-family: var(--font-display);
  color: var(--amber);
}

.stat-item span {
  font-size: 0.8rem;
  color: var(--text-muted);
}

/* Before / After Bansal Canteen Comparison */
.canteen-showcase {
  display: grid;
  grid-template-columns: 1.35fr 0.95fr;
  gap: 2rem;
  align-items: center;
}

.compare-card {
  position: relative;
  border-radius: var(--radius-lg);
  overflow: hidden;
  border: 1px solid var(--border-glow);
  box-shadow: var(--shadow-lg);
  aspect-ratio: 4 / 3;
  background: #0d0f24;
  user-select: none;
}

.compare-img {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.compare-anime-wrap {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  overflow: hidden;
  clip-path: inset(0 0 0 50%);
}

.compare-divider {
  position: absolute;
  top: 0;
  bottom: 0;
  left: 50%;
  width: 3px;
  background: var(--sakura);
  box-shadow: 0 0 18px rgba(255, 179, 198, 0.9);
  pointer-events: none;
  z-index: 4;
}

.compare-handle {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 46px;
  height: 46px;
  border-radius: 50%;
  background: var(--grad-sunset);
  color: #0b0c1d;
  font-weight: 800;
  display: grid;
  place-items: center;
  box-shadow: 0 8px 25px rgba(0, 0, 0, 0.5);
  pointer-events: none;
  z-index: 5;
}

.compare-range {
  position: absolute;
  inset: 0;
  width: 100%;
  height: 100%;
  opacity: 0;
  cursor: ew-resize;
  z-index: 6;
}

.compare-badge {
  position: absolute;
  bottom: 1rem;
  z-index: 3;
  padding: 0.38rem 0.85rem;
  border-radius: 999px;
  font-size: 0.78rem;
  font-weight: 700;
  backdrop-filter: blur(10px);
}

.compare-badge.left {
  left: 1rem;
  background: rgba(11, 12, 29, 0.75);
  border: 1px solid rgba(255, 255, 255, 0.2);
}

.compare-badge.right {
  right: 1rem;
  background: rgba(255, 107, 139, 0.85);
  color: #0b0c1d;
}

.canteen-story-box {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  padding: 2rem;
  backdrop-filter: blur(14px);
}

.canteen-story-box h3 {
  font-family: var(--font-display);
  font-size: 1.55rem;
  margin-bottom: 0.75rem;
}

.canteen-story-box p {
  color: var(--text-muted);
  margin-bottom: 1.2rem;
}

.quote-pill {
  background: rgba(255, 183, 3, 0.09);
  border-left: 3px solid var(--amber);
  padding: 0.9rem 1.1rem;
  border-radius: 0 12px 12px 0;
  font-style: italic;
  color: #fde68a;
  margin-bottom: 1.25rem;
  font-size: 0.94rem;
}

.mode-switch {
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem;
}

/* Episodes / Seasons Grid */
.episodes-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 1.6rem;
}

.episode-card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-lg);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  transition: transform 0.25s ease, border-color 0.25s ease;
}

.episode-card:hover {
  transform: translateY(-5px);
  border-color: var(--border-glow);
}

.episode-media {
  position: relative;
  aspect-ratio: 16 / 9;
  overflow: hidden;
  cursor: pointer;
}

.episode-media img {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.45s ease;
}

.episode-card:hover .episode-media img {
  transform: scale(1.05);
}

.episode-num {
  position: absolute;
  top: 0.9rem;
  left: 0.9rem;
  background: rgba(11, 12, 29, 0.8);
  border: 1px solid rgba(255, 179, 198, 0.35);
  color: var(--sakura);
  font-size: 0.75rem;
  font-weight: 700;
  padding: 0.3rem 0.75rem;
  border-radius: 999px;
}

.episode-body {
  padding: 1.4rem 1.5rem 1.6rem;
}

.episode-meta {
  font-size: 0.8rem;
  color: var(--cyan);
  font-weight: 600;
  margin-bottom: 0.4rem;
}

.episode-body h3 {
  font-family: var(--font-display);
  font-size: 1.3rem;
  margin-bottom: 0.55rem;
}

.episode-body p {
  color: var(--text-muted);
  font-size: 0.94rem;
}

/* Filter Tabs & Polaroid Memory Wall */
.filter-bar {
  display: flex;
  flex-wrap: wrap;
  gap: 0.6rem;
  align-items: center;
}

.memory-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(270px, 1fr));
  gap: 1.5rem;
}

.polaroid-card {
  background: linear-gradient(180deg, #1b2048 0%, #141735 100%);
  border: 1px solid var(--border-subtle);
  border-radius: 18px;
  padding: 0.9rem 0.9rem 1.2rem;
  box-shadow: 0 16px 36px rgba(5, 6, 20, 0.45);
  transition: transform 0.25s ease, border-color 0.25s ease;
  display: flex;
  flex-direction: column;
}

.polaroid-card:hover {
  transform: translateY(-6px) rotate(-0.5deg);
  border-color: var(--sakura);
}

.polaroid-photo {
  position: relative;
  border-radius: 12px;
  overflow: hidden;
  aspect-ratio: 4 / 3;
  margin-bottom: 0.9rem;
  cursor: pointer;
}

.polaroid-photo img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.polaroid-tag {
  position: absolute;
  bottom: 0.6rem;
  left: 0.6rem;
  background: rgba(11, 12, 29, 0.8);
  color: var(--amber);
  font-size: 0.72rem;
  font-weight: 700;
  padding: 0.25rem 0.65rem;
  border-radius: 999px;
}

.polaroid-title {
  font-family: var(--font-display);
  font-size: 1.08rem;
  font-weight: 700;
  margin-bottom: 0.35rem;
}

.polaroid-caption {
  font-size: 0.88rem;
  color: var(--text-muted);
  flex: 1;
}

.polaroid-footer {
  margin-top: 0.85rem;
  padding-top: 0.7rem;
  border-top: 1px dashed rgba(255, 255, 255, 0.12);
  display: flex;
  flex-direction: column;
  gap: 0.6rem;
  font-size: 0.78rem;
  color: var(--text-dim);
}

.polaroid-meta-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 0.5rem;
}

.hype-rank-badge {
  background: linear-gradient(135deg, rgba(255, 107, 139, 0.22), rgba(255, 183, 3, 0.25));
  border: 1px solid rgba(255, 183, 3, 0.45);
  color: #fde68a;
  font-size: 0.7rem;
  font-weight: 800;
  padding: 0.18rem 0.55rem;
  border-radius: 999px;
  letter-spacing: 0.04em;
}

.yt-action-bar {
  display: flex;
  align-items: center;
  gap: 0.42rem;
  flex-wrap: wrap;
}

.yt-btn {
  position: relative;
  border: 1px solid rgba(255, 255, 255, 0.14);
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-main);
  padding: 0.34rem 0.68rem;
  border-radius: 999px;
  cursor: pointer;
  font-size: 0.77rem;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 0.32rem;
  transition: transform 0.16s ease, background 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}

.yt-btn:hover {
  transform: translateY(-1px);
  background: rgba(255, 255, 255, 0.13);
}

.yt-btn.liked {
  background: rgba(255, 107, 139, 0.22);
  border-color: var(--coral);
  color: #ffd6e0;
}

/* YouTube-style Hype Button */
.yt-btn-hype {
  background: linear-gradient(135deg, rgba(255, 77, 121, 0.2), rgba(255, 183, 3, 0.2), rgba(167, 139, 250, 0.22));
  border-color: rgba(255, 179, 198, 0.45);
  color: #fff3c4;
}

.yt-btn-hype:hover {
  background: linear-gradient(135deg, rgba(255, 77, 121, 0.38), rgba(255, 183, 3, 0.38), rgba(167, 139, 250, 0.38));
  box-shadow: 0 0 16px rgba(255, 183, 3, 0.38);
}

.yt-btn-hype.hyped {
  background: linear-gradient(135deg, #ff4d79 0%, #ffb703 55%, #a78bfa 100%);
  color: #0b0c1d;
  border-color: transparent;
  font-weight: 800;
  box-shadow: 0 6px 20px rgba(255, 107, 139, 0.42);
}

.yt-btn-repost.reposted {
  background: rgba(94, 234, 212, 0.2);
  border-color: var(--cyan);
  color: #ccfbf1;
}

.yt-btn-delete {
  margin-left: auto;
  border-color: rgba(255, 107, 139, 0.28);
  color: #fda4af;
}

.yt-btn-delete:hover {
  background: rgba(239, 68, 68, 0.25);
  border-color: #f87171;
  color: #fee2e2;
}

.wall-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 0.55rem;
  align-items: center;
}

.wall-delete-toggle {
  border-color: rgba(248, 113, 113, 0.45);
  background: rgba(239, 68, 68, 0.14);
  color: #fecaca;
}

.wall-delete-toggle.active {
  background: linear-gradient(135deg, #ef4444, #f97316);
  color: #0b0c1d;
  border-color: transparent;
}

.memory-grid.delete-mode .yt-btn-delete {
  background: rgba(239, 68, 68, 0.35);
  border-color: #f87171;
  color: #ffffff;
  box-shadow: 0 0 14px rgba(239, 68, 68, 0.45);
  animation: pulse 1.3s infinite;
}

.add-memory-tile {
  border: 2px dashed rgba(255, 179, 198, 0.35);
  background: rgba(22, 26, 58, 0.45);
  border-radius: 18px;
  min-height: 260px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 0.65rem;
  padding: 1.5rem;
  color: var(--sakura);
  cursor: pointer;
  transition: transform 0.2s ease, border-color 0.2s ease, background 0.2s ease;
}

.add-memory-tile:hover {
  transform: translateY(-4px);
  border-color: var(--amber);
  background: rgba(255, 107, 139, 0.12);
}

.add-memory-plus {
  width: 54px;
  height: 54px;
  border-radius: 50%;
  background: var(--grad-sunset);
  color: #0b0c1d;
  font-size: 1.6rem;
  font-weight: 800;
  display: grid;
  place-items: center;
}

.hype-float {
  position: absolute;
  top: -12px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 0.72rem;
  font-weight: 800;
  color: var(--amber);
  pointer-events: none;
  white-space: nowrap;
  animation: floatUpFade 0.85s ease forwards;
}

@keyframes floatUpFade {
  0% { opacity: 1; transform: translate(-50%, 0) scale(0.95); }
  100% { opacity: 0; transform: translate(-50%, -26px) scale(1.12); }
}

.toast-banner {
  position: fixed;
  bottom: 1.5rem;
  right: 1.5rem;
  z-index: 95;
  background: rgba(20, 24, 56, 0.94);
  border: 1px solid var(--border-glow);
  color: var(--text-main);
  padding: 0.75rem 1.2rem;
  border-radius: 999px;
  font-size: 0.86rem;
  font-weight: 600;
  box-shadow: var(--shadow-lg);
  backdrop-filter: blur(12px);
  opacity: 0;
  transform: translateY(12px);
  pointer-events: none;
  transition: opacity 0.22s ease, transform 0.22s ease;
}

.toast-banner.show {
  opacity: 1;
  transform: translateY(0);
}

/* Vibe Coding Blueprint (from Batch Memories PDF) */
.phases-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 1.2rem;
}

.phase-card {
  background: var(--bg-card);
  border: 1px solid var(--border-subtle);
  border-radius: var(--radius-md);
  padding: 1.35rem;
  position: relative;
  overflow: hidden;
}

.phase-card::before {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--grad-sunset);
}

.phase-label {
  font-size: 0.75rem;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.1em;
  color: var(--sakura);
  margin-bottom: 0.4rem;
}

.phase-card h3 {
  font-family: var(--font-display);
  font-size: 1.12rem;
  margin-bottom: 0.75rem;
}

.phase-steps {
  list-style: none;
  display: flex;
  flex-direction: column;
  gap: 0.48rem;
}

.phase-steps li {
  font-size: 0.86rem;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  gap: 0.5rem;
}

.step-num {
  width: 22px;
  height: 22px;
  border-radius: 6px;
  background: rgba(94, 234, 212, 0.14);
  color: var(--cyan);
  font-size: 0.73rem;
  font-weight: 700;
  display: grid;
  place-items: center;
  flex-shrink: 0;
}

/* Modal & Lightbox */
.modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(5, 6, 18, 0.84);
  backdrop-filter: blur(10px);
  z-index: 80;
  display: none;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
}

.modal-backdrop.open {
  display: flex;
}

.modal-box {
  width: 100%;
  max-width: 560px;
  background: #141838;
  border: 1px solid var(--border-glow);
  border-radius: var(--radius-lg);
  padding: 1.8rem;
  box-shadow: var(--shadow-lg);
  max-height: 92vh;
  overflow-y: auto;
}

.lightbox-box {
  max-width: 920px;
  padding: 1.2rem;
}

.lightbox-img {
  width: 100%;
  max-height: 68vh;
  object-fit: contain;
  border-radius: 14px;
  background: #090a18;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 1.2rem;
}

.close-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: 1px solid var(--border-subtle);
  background: rgba(255, 255, 255, 0.06);
  color: var(--text-main);
  font-size: 1.1rem;
  cursor: pointer;
}

.form-group {
  margin-bottom: 1rem;
}

.form-group label {
  display: block;
  font-size: 0.84rem;
  font-weight: 600;
  color: var(--sakura);
  margin-bottom: 0.4rem;
}

.form-group input,
.form-group textarea,
.form-group select {
  width: 100%;
  padding: 0.72rem 0.9rem;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.16);
  background: rgba(9, 10, 25, 0.7);
  color: var(--text-main);
  font-family: inherit;
  font-size: 0.92rem;
}

.form-group textarea {
  min-height: 90px;
  resize: vertical;
}

/* Footer */
footer {
  border-top: 1px solid var(--border-subtle);
  background: rgba(8, 9, 22, 0.85);
  padding: 2.5rem 1.5rem;
  text-align: center;
  position: relative;
  z-index: 3;
}

.footer-inner {
  max-width: 1220px;
  margin: 0 auto;
}

.footer-sig {
  font-family: var(--font-display);
  font-size: 1.15rem;
  font-weight: 700;
  margin-bottom: 0.4rem;
}

.footer-sub {
  font-size: 0.86rem;
  color: var(--text-dim);
}

/* Responsive */
/* Maximize / Fullscreen Cinema Mode */
body.max-mode .nav-inner,
body.max-mode .hero,
body.max-mode .section,
body.max-mode .footer-inner {
  max-width: 96vw;
}

body.max-mode .hero-frame {
  min-height: 76vh;
}

.lightbox-box.max-lightbox {
  max-width: 96vw;
  width: 96vw;
  max-height: 95vh;
}

.lightbox-box.max-lightbox .lightbox-img {
  max-height: 80vh;
}

/* Floating Anime Music Dock */
.music-dock {
  position: fixed;
  bottom: 1.25rem;
  left: 1.25rem;
  z-index: 60;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  background: rgba(15, 18, 44, 0.88);
  border: 1px solid var(--border-glow);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  padding: 0.65rem 0.9rem;
  border-radius: 18px;
  box-shadow: var(--shadow-lg);
}

.dock-play-btn {
  width: 40px;
  height: 40px;
  border-radius: 50%;
  border: none;
  background: var(--grad-sunset);
  color: #0b0c1d;
  font-size: 0.95rem;
  font-weight: 800;
  cursor: pointer;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  transition: transform 0.18s ease;
}

.dock-play-btn:hover {
  transform: scale(1.07);
}

.dock-info {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
}

.dock-top {
  display: flex;
  align-items: center;
  gap: 0.55rem;
}

.track-select {
  background: rgba(255, 255, 255, 0.08);
  color: var(--text-main);
  border: 1px solid rgba(255, 255, 255, 0.14);
  border-radius: 8px;
  padding: 0.22rem 0.45rem;
  font-size: 0.78rem;
  font-weight: 600;
  cursor: pointer;
}

.track-select option {
  background: #141838;
  color: var(--text-main);
}

.eq-bars {
  display: flex;
  align-items: flex-end;
  gap: 2px;
  height: 14px;
}

.eq-bars span {
  width: 3px;
  height: 4px;
  border-radius: 2px;
  background: var(--sakura);
  transition: height 0.2s ease;
}

.eq-bars.playing span {
  animation: eqBounce 0.7s ease-in-out infinite alternate;
}

.eq-bars.playing span:nth-child(2) { animation-delay: 0.15s; background: var(--amber); }
.eq-bars.playing span:nth-child(3) { animation-delay: 0.3s; background: var(--cyan); }
.eq-bars.playing span:nth-child(4) { animation-delay: 0.45s; background: var(--violet); }

@keyframes eqBounce {
  0% { height: 4px; }
  100% { height: 14px; }
}

.dock-controls {
  display: flex;
  align-items: center;
  gap: 0.45rem;
}

.vol-icon {
  font-size: 0.78rem;
}

#volume-slider {
  width: 92px;
  accent-color: #ff6b8b;
  cursor: pointer;
}

.max-vibe-btn {
  border: 1px solid rgba(255, 183, 3, 0.55);
  background: rgba(255, 183, 3, 0.16);
  color: #fde68a;
  font-size: 0.68rem;
  font-weight: 800;
  padding: 0.18rem 0.48rem;
  border-radius: 6px;
  cursor: pointer;
  letter-spacing: 0.05em;
}

.max-vibe-btn.active {
  background: var(--grad-sunset);
  color: #0b0c1d;
  border-color: transparent;
}

@media (max-width: 960px) {
  .canteen-showcase,
  .episodes-grid {
    grid-template-columns: 1fr;
  }
  .phases-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .nav-links {
    display: none;
  }
}

@media (max-width: 580px) {
  .phases-grid {
    grid-template-columns: 1fr;
  }
  .hero-content {
    padding: 1.75rem;
  }
}

</style>
</head>
<body>
  <div class="film-grain" aria-hidden="true"></div>
  <canvas id="sakura-canvas" aria-hidden="true"></canvas>

  <header class="navbar">
    <div class="nav-inner">
      <a href="#top" class="brand">
        <div class="brand-badge">NJ</div>
        <div class="brand-text">
          <strong>Nimesh Jain</strong>
          <span>Bansal College • Anime Archive</span>
        </div>
      </a>

      <ul class="nav-links">
        <li><a href="#canteen">Bansal Canteen</a></li>
        <li><a href="#episodes">Anime Chapters</a></li>
        <li><a href="#memories">Memory Wall</a></li>
        <li><a href="#vibe-blueprint">Vibe Coding</a></li>
      </ul>

      <div class="nav-actions">
        <button id="music-toggle" class="pill-btn" type="button" title="Toggle Anime Music Player">
          <span id="music-icon">🎵</span>
          <span id="music-label">Music: Off</span>
        </button>
        <button id="sakura-toggle" class="pill-btn active" type="button" title="Toggle Sakura Petals">
          <span>🌸</span>
          <span id="sakura-label">Sakura: On</span>
        </button>
        <button id="maximize-toggle" class="pill-btn" type="button" title="Maximize Fullscreen & Cinema Width">
          <span>⛶</span>
          <span id="maximize-label">Maximize</span>
        </button>
        <button id="open-add-modal" class="pill-btn active" type="button">
          <span>＋ Add Memory</span>
        </button>
      </div>
    </div>
  </header>

  <main id="top">
    <!-- HERO SECTION -->
    <section class="hero">
      <div class="hero-frame">
        <img
          src="assets/anime-campus-hero.jpg"
          alt="Anime illustration of Bansal college campus at golden hour"
          class="hero-bg"
        />
        <div class="hero-overlay"></div>

        <div class="hero-top-hud">
          <div class="hud-chip">
            <span class="hud-dot"></span>
            <span>LOCALHOST ARCHIVE • CURATED BY <strong>NIMESH JAIN</strong></span>
          </div>
          <div class="hud-chip">
            <span>🎬 SEASON 01–04 • BANSAL COLLEGE</span>
          </div>
        </div>

        <div class="hero-content">
          <p class="hero-jp">GOLDEN DAYS ARCHIVE — BATCH MEMORIES BY NIMESH JAIN</p>
          <h1 class="hero-title">
            Bansal College <span class="gradient-text">Anime Memories</span>
          </h1>
          <p class="hero-desc">
            Every chai break at the Bansal Canteen, every late-night vibe coding sprint, and every golden-hour walk across campus — transformed into an interactive Makoto Shinkai-inspired anime chronicle for <strong>Nimesh Jain</strong> &amp; the batch.
          </p>

          <div class="hero-cta-row">
            <a href="#canteen" class="btn-primary">✨ See Bansal Canteen Anime Transform</a>
            <a href="#memories" class="btn-secondary">📸 Explore Memory Wall</a>
          </div>

          <div class="hero-stats">
            <div class="stat-item">
              <strong>Nimesh Jain</strong>
              <span>Archive Creator</span>
            </div>
            <div class="stat-item">
              <strong>Bansal Canteen</strong>
              <span>Real Photo + Anime Remix</span>
            </div>
            <div class="stat-item">
              <strong id="memory-count">13 Memories</strong>
              <span>Saved on Localhost</span>
            </div>
            <div class="stat-item">
              <strong>4 Phases</strong>
              <span>Vibe Coding Blueprint</span>
            </div>
          </div>
        </div>
      </div>
    </section>

    <!-- BANSAL CANTEEN REAL VS ANIME SLIDER -->
    <section id="canteen" class="section">
      <div class="section-header">
        <div>
          <span class="ep-tag">🍱 EPISODE SPECIAL • REALITY TO ANIME</span>
          <h2 class="section-title">Bansal Campus: Real Photo ↔ Anime Universe</h2>
          <p class="section-subtitle">
            Switch between your real <strong>Bansal Canteen</strong> and <strong>Bansal Auditorium</strong> photos and drag the glowing sakura slider to see their anime slice-of-life transformations.
          </p>
        </div>
        <div class="mode-switch" id="scene-switch">
          <button class="pill-btn active" type="button" data-scene="canteen">🍱 Bansal Canteen</button>
          <button class="pill-btn" type="button" data-scene="auditorium">🎭 Bansal Auditorium</button>
        </div>
      </div>

      <div class="canteen-showcase">
        <div class="compare-card" id="compare-card">
          <img
            id="compare-real-img"
            src="assets/real-bansal-canteen.webp"
            alt="Original real photograph of Bansal Canteen"
            class="compare-img"
          />
          <div class="compare-anime-wrap" id="compare-anime-wrap">
            <img
              id="compare-anime-img"
              src="assets/anime-bansal-canteen.jpg"
              alt="Anime reimagining of Bansal Canteen"
              class="compare-img"
            />
          </div>

          <div class="compare-divider" id="compare-divider"></div>
          <div class="compare-handle" id="compare-handle">⇄</div>
          <input
            type="range"
            min="0"
            max="100"
            value="52"
            aria-label="Slide between real Bansal photo and anime version"
            class="compare-range"
            id="compare-range"
          />

          <span class="compare-badge left">📷 Real Bansal Photo</span>
          <span class="compare-badge right">🌸 Anime Edition</span>
        </div>

        <div class="canteen-story-box">
          <span class="ep-tag" id="scene-tag">📍 BANSAL CANTEEN • FAVORITE HANGOUT</span>
          <h3 id="scene-title">Steel Stools, Blazers &amp; Endless Stories</h3>
          <p id="scene-desc">
            Right under the green <strong>Bansal Canteen</strong> sign, between lectures and lab submissions, this is where Nimesh Jain and friends turned 15-minute breaks into unforgettable core memories.
          </p>
          <div class="quote-pill" id="scene-quote">
            “Same steel tables, same counter window — just seen through the warm golden lens of anime nostalgia.”
          </div>
          <div class="mode-switch" id="split-presets">
            <button class="pill-btn" type="button" data-split="0">100% Anime</button>
            <button class="pill-btn active" type="button" data-split="52">50/50 Split</button>
            <button class="pill-btn" type="button" data-split="100">100% Real Photo</button>
          </div>
        </div>
      </div>
    </section>

    <!-- ANIME CHAPTERS / EPISODES -->
    <section id="episodes" class="section">
      <div class="section-header">
        <div>
          <span class="ep-tag">🎞️ SEASONS OF BANSAL</span>
          <h2 class="section-title">Anime Memory Chapters</h2>
          <p class="section-subtitle">
            Click any chapter frame to open Cinema Lightbox Mode with full-screen artwork.
          </p>
        </div>
      </div>

      <div class="episodes-grid">
        <article class="episode-card">
          <div class="episode-media" data-lightbox="assets/anime-campus-hero.jpg" data-title="EP. 01 — Golden Hour at Bansal Gate" data-desc="First semester nerves turning into lifelong friendships across the Bansal campus courtyard.">
            <img src="assets/anime-campus-hero.jpg" alt="Anime Bansal campus courtyard at sunset" />
            <span class="episode-num">EP. 01 • OPENING</span>
          </div>
          <div class="episode-body">
            <div class="episode-meta">CAMPUS COURTYARD • SUNSET ARC</div>
            <h3>First Steps &amp; Golden Hour Walks</h3>
            <p>Backpacks heavy with notebooks, skies painted coral and indigo, and the feeling that every semester ahead was a new anime season.</p>
          </div>
        </article>

        <article class="episode-card">
          <div class="episode-media" data-lightbox="assets/anime-bansal-canteen.jpg" data-title="EP. 02 — Afternoon Break at Bansal Canteen" data-desc="Samosas, chai, blazer pockets, and loud laughter at the stainless-steel tables.">
            <img src="assets/anime-bansal-canteen.jpg" alt="Anime Bansal Canteen scene" />
            <span class="episode-num">EP. 02 • CANTEEN</span>
          </div>
          <div class="episode-body">
            <div class="episode-meta">BANSAL CANTEEN • SLICE OF LIFE</div>
            <h3>Steel Stools &amp; Chai Debates</h3>
            <p>Standing in line at the canteen counter while someone saves seats on the steel stools — the real heart of college life.</p>
          </div>
        </article>

        <article class="episode-card">
          <div class="episode-media" data-lightbox="assets/anime-vibe-coding.jpg" data-title="EP. 03 — Midnight Vibe Coding Sprint" data-desc="Debugging together under desk lamps, steaming chai, and shipping ideas before sunrise.">
            <img src="assets/anime-vibe-coding.jpg" alt="Anime students vibe coding together at night" />
            <span class="episode-num">EP. 03 • LAB &amp; CODE</span>
          </div>
          <div class="episode-body">
            <div class="episode-meta">VIBE CODING • HACKATHON NIGHT</div>
            <h3>Chai, Lo-Fi &amp; Late-Night Commits</h3>
            <p>Where Nimesh Jain &amp; squad turned wild ideas into working localhost builds — fueled by playlists, sticky notes, and sheer momentum.</p>
          </div>
        </article>

        <article class="episode-card">
          <div class="episode-media" data-lightbox="assets/anime-batch-farewell.jpg" data-title="EP. 04 — Starlight Batch Farewell" data-desc="Blazers, polaroids, string lights, and a promise to never forget our Bansal days.">
            <img src="assets/anime-batch-farewell.jpg" alt="Anime college batch farewell under string lights" />
            <span class="episode-num">EP. 04 • FINALE</span>
          </div>
          <div class="episode-body">
            <div class="episode-meta">ROOFTOP FAREWELL • BATCH MEMORIES</div>
            <h3>Polaroids Under Twilight Lights</h3>
            <p>One last group selfie in college blazers as string lights glow overhead — freezing the whole batch in one unforgettable frame.</p>
          </div>
        </article>
      </div>
    </section>

    <!-- INTERACTIVE POLAROID MEMORY WALL -->
    <section id="memories" class="section">
      <div class="section-header">
        <div>
          <span class="ep-tag">📸 INTERACTIVE SCRAPBOOK</span>
          <h2 class="section-title">Nimesh Jain’s Polaroid Memory Wall</h2>
          <p class="section-subtitle">
            Filter memories by vibe, hype or repost your favorites, or add and delete Bansal photos directly on your scrapbook.
          </p>
        </div>

        <div class="wall-actions">
          <button class="pill-btn active" id="wall-add-btn" type="button">＋ Add Memory</button>
          <button class="pill-btn wall-delete-toggle" id="wall-delete-mode-btn" type="button" title="Toggle highlight on Delete buttons">🗑️ Delete Memory</button>
          <button class="pill-btn" id="wall-restore-btn" type="button" title="Restore deleted default memories">↺ Restore Default</button>
        </div>

        <div class="filter-bar" id="filter-bar">
          <button class="pill-btn active" type="button" data-filter="all">All</button>
          <button class="pill-btn" type="button" data-filter="hyped">⚡ Most Hyped</button>
          <button class="pill-btn" type="button" data-filter="reposted">🔁 Reposted</button>
          <button class="pill-btn" type="button" data-filter="canteen">Bansal Canteen</button>
          <button class="pill-btn" type="button" data-filter="auditorium">Auditorium</button>
          <button class="pill-btn" type="button" data-filter="fest">Fest Night</button>
          <button class="pill-btn" type="button" data-filter="bus">Bus Ride</button>
          <button class="pill-btn" type="button" data-filter="campus">Campus</button>
          <button class="pill-btn" type="button" data-filter="coding">Vibe Coding</button>
          <button class="pill-btn" type="button" data-filter="farewell">Farewell</button>
          <button class="pill-btn" type="button" data-filter="custom">Uploaded</button>
        </div>
      </div>

      <div class="memory-grid" id="memory-grid"></div>
    </section>

    <!-- VIBE CODING 4-PHASE BLUEPRINT (FROM BATCH MEMORIES PDF) -->
    <section id="vibe-blueprint" class="section">
      <div class="section-header">
        <div>
          <span class="ep-tag">⚡ VIBE CODING SDLC • BATCH MEMORIES</span>
          <h2 class="section-title">How We Vibe-Coded This Archive</h2>
          <p class="section-subtitle">
            Inspired by the 4-Phase Batch Memories framework — taking an idea from Discovery to a live localhost anime experience.
          </p>
        </div>
      </div>

      <div class="phases-grid">
        <div class="phase-card">
          <div class="phase-label">Phase 1</div>
          <h3>Discovery &amp; Strategy</h3>
          <ul class="phase-steps">
            <li><span class="step-num">1</span> Idea: Anime Bansal memories</li>
            <li><span class="step-num">2</span> Research: Real photo + Shinkai mood</li>
            <li><span class="step-num">3</span> User: Nimesh Jain &amp; Batch</li>
            <li><span class="step-num">4</span> PRD: Gallery, slider &amp; upload</li>
          </ul>
        </div>

        <div class="phase-card">
          <div class="phase-label">Phase 2</div>
          <h3>Foundation &amp; Design</h3>
          <ul class="phase-steps">
            <li><span class="step-num">5</span> Stack: HTML5, CSS3, JS &amp; Python</li>
            <li><span class="step-num">6</span> Architecture: Localhost + LocalStorage</li>
            <li><span class="step-num">7</span> Design: Twilight sakura UI &amp; AI art</li>
            <li><span class="step-num">8</span> Rules: Fast, zero-dependency</li>
          </ul>
        </div>

        <div class="phase-card">
          <div class="phase-label">Phase 3</div>
          <h3>Build &amp; Verify</h3>
          <ul class="phase-steps">
            <li><span class="step-num">10</span> Setup: Bansal project folder</li>
            <li><span class="step-num">11</span> Dev: Slider, sakura &amp; lightbox</li>
            <li><span class="step-num">12</span> Testing: Local HTTP probe</li>
            <li><span class="step-num">14</span> Review: Responsive anime polish</li>
          </ul>
        </div>

        <div class="phase-card">
          <div class="phase-label">Phase 4</div>
          <h3>Release &amp; Evolve</h3>
          <ul class="phase-steps">
            <li><span class="step-num">15</span> Preview: Live on localhost:5500</li>
            <li><span class="step-num">16</span> QA: Upload &amp; filter checks</li>
            <li><span class="step-num">17</span> Deploy: Ready to share with batch</li>
            <li><span class="step-num">18</span> Evolve: Add your own photos!</li>
          </ul>
        </div>
      </div>
    </section>
  </main>

  <footer>
    <div class="footer-inner">
      <div class="footer-sig">🌸 Nimesh Jain • Bansal College Anime Memories</div>
      <p class="footer-sub">
        Built with Vibe Coding on Localhost • Real Bansal Canteen photo + custom anime illustrations
      </p>
    </div>
  </footer>

  <!-- ADD MEMORY MODAL -->
  <div class="modal-backdrop" id="add-modal" aria-hidden="true">
    <div class="modal-box">
      <div class="modal-header">
        <h3>✨ Add a Bansal College Memory</h3>
        <button class="close-btn" id="close-add-modal" type="button" aria-label="Close">✕</button>
      </div>
      <form id="memory-form">
        <div class="form-group">
          <label for="mem-title">Memory Title</label>
          <input id="mem-title" type="text" placeholder="e.g., Rainy Day Chai Outside Bansal Block B" required />
        </div>
        <div class="form-group">
          <label for="mem-category">Chapter / Tag</label>
          <select id="mem-category">
            <option value="canteen">Bansal Canteen</option>
            <option value="auditorium">Auditorium</option>
            <option value="fest">Fest Night</option>
            <option value="bus">Bus Ride</option>
            <option value="campus">Campus</option>
            <option value="coding">Vibe Coding</option>
            <option value="farewell">Farewell</option>
            <option value="custom" selected>Uploaded / Custom</option>
          </select>
        </div>
        <div class="form-group">
          <label for="mem-author">Added By</label>
          <input id="mem-author" type="text" value="Nimesh Jain" required />
        </div>
        <div class="form-group">
          <label for="mem-caption">Story / Quote</label>
          <textarea id="mem-caption" placeholder="Write the memory behind this moment..." required></textarea>
        </div>
        <div class="form-group">
          <label for="mem-photo">Upload Photo (optional — uses anime campus art if empty)</label>
          <input id="mem-photo" type="file" accept="image/*" />
        </div>
        <button type="submit" class="btn-primary" style="width: 100%; justify-content: center;">
          🌸 Save to Memory Wall
        </button>
      </form>
    </div>
  </div>

  <!-- CINEMA LIGHTBOX -->
  <div class="modal-backdrop" id="lightbox-modal" aria-hidden="true">
    <div class="modal-box lightbox-box" id="lightbox-box">
      <div class="modal-header">
        <div>
          <h3 id="lightbox-title">Memory Frame</h3>
          <p id="lightbox-desc" style="font-size: 0.88rem; color: var(--text-muted); margin-top: 0.25rem;"></p>
        </div>
        <div style="display: flex; gap: 0.5rem; align-items: center;">
          <button class="pill-btn" id="lightbox-max-btn" type="button" title="Maximize photo">⛶ Max View</button>
          <button class="close-btn" id="close-lightbox" type="button" aria-label="Close">✕</button>
        </div>
      </div>
      <img id="lightbox-img" class="lightbox-img" src="" alt="Expanded memory preview" />
    </div>
  </div>

  <!-- FLOATING ANIME MUSIC DOCK -->
  <aside class="music-dock" id="music-dock" aria-label="Anime Music Player">
    <button class="dock-play-btn" id="dock-play-btn" type="button" title="Play / Pause Music">▶</button>
    <div class="dock-info">
      <div class="dock-top">
        <select id="track-select" class="track-select" aria-label="Select anime music track">
          <option value="sakura">🌸 Sakura Sunset Lo-Fi</option>
          <option value="canteen">☕ Bansal Canteen Rain</option>
          <option value="coding">⚡ Midnight Vibe Coding</option>
        </select>
        <div class="eq-bars" id="eq-bars" aria-hidden="true">
          <span></span><span></span><span></span><span></span>
        </div>
      </div>
      <div class="dock-controls">
        <span class="vol-icon">🔊</span>
        <input id="volume-slider" type="range" min="0" max="100" value="85" aria-label="Music volume" />
        <button id="max-vibe-btn" class="max-vibe-btn" type="button" title="Max volume, max sakura & fullscreen">MAX</button>
      </div>
    </div>
  </aside>

  <div class="toast-banner" id="toast-banner" role="status" aria-live="polite"></div>
  <script>
// Curated anime & real Bansal memories + Python `/api/photos`, `/api/upload`, and `/api/react` integration
const STATE_KEY = 'nimeshjain_bansal_user_state_v2';

const ANIME_CORE_MEMORIES = [
  {
    id: 'mem-real-canteen',
    title: 'Real Snapshot: Bansal Canteen',
    category: 'canteen',
    tagLabel: 'REAL PHOTO • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/real-bansal-canteen.webp',
    caption: 'The original photo from Bansal Canteen — blazers, backpacks, steel stools, and waiting for snacks at the counter.',
    likes: 42,
    hypes: 120,
    reposts: 9
  },
  {
    id: 'mem-anime-canteen',
    title: 'Anime Remix: Bansal Canteen',
    category: 'canteen',
    tagLabel: 'ANIME • BANSAL',
    author: 'Nimesh Jain',
    image: 'assets/anime-bansal-canteen.jpg',
    caption: 'Our real Bansal Canteen photo transformed into golden-hour Makoto Shinkai anime sunlight.',
    likes: 68,
    hypes: 240,
    reposts: 18
  },
  {
    id: 'mem-anime-auditorium',
    title: 'Anime Remix: Bansal Auditorium',
    category: 'auditorium',
    tagLabel: 'ANIME • AUDITORIUM',
    author: 'Nimesh Jain',
    image: 'assets/anime-bansal-auditorium.jpg',
    caption: 'Packed Bansal Auditorium seminar reimagined with warm anime cinema lighting and navy blazers.',
    likes: 59,
    hypes: 180,
    reposts: 14
  },
  {
    id: 'mem-campus-sunset',
    title: 'Walking Out After Last Lecture',
    category: 'campus',
    tagLabel: 'EP. 01 • CAMPUS',
    author: 'Nimesh Jain',
    image: 'assets/anime-campus-hero.jpg',
    caption: 'Sky glowing coral and violet above the courtyard when a tough week finally ended with good friends.',
    likes: 54,
    hypes: 150,
    reposts: 11
  },
  {
    id: 'mem-vibe-coding',
    title: '02:00 AM Vibe Coding Session',
    category: 'coding',
    tagLabel: 'EP. 03 • VIBE CODING',
    author: 'Nimesh Jain',
    image: 'assets/anime-vibe-coding.jpg',
    caption: 'Four laptops, one shared playlist, steaming chai, and building projects from scratch until sunrise.',
    likes: 61,
    hypes: 210,
    reposts: 16
  },
  {
    id: 'mem-farewell',
    title: 'Batch Farewell Under String Lights',
    category: 'farewell',
    tagLabel: 'EP. 04 • FAREWELL',
    author: 'Nimesh Jain',
    image: 'assets/anime-batch-farewell.jpg',
    caption: 'College blazers, polaroid prints, and promises to meet back at Bansal Canteen someday.',
    likes: 79,
    hypes: 260,
    reposts: 22
  }
];

const SCENES = {
  canteen: {
    real: 'assets/real-bansal-canteen.webp',
    anime: 'assets/anime-bansal-canteen.jpg',
    tag: '📍 BANSAL CANTEEN • FAVORITE HANGOUT',
    title: 'Steel Stools, Blazers & Endless Stories',
    desc: 'Right under the green Bansal Canteen sign, between lectures and lab submissions, this is where Nimesh Jain and friends turned 15-minute breaks into unforgettable core memories.',
    quote: '“Same steel tables, same counter window — just seen through the warm golden lens of anime nostalgia.”'
  },
  auditorium: {
    real: 'assets/real-bansal-auditorium.jpg',
    anime: 'assets/anime-bansal-auditorium.jpg',
    tag: '🎭 BANSAL AUDITORIUM • SEMINAR ARC',
    title: 'Full House in Navy Blazers & Blue Shirts',
    desc: 'Orientations, tech talks, and batch-wide events inside the Bansal Auditorium — every row packed with friends whispering jokes before the speaker starts.',
    quote: '“From the stage podium to the back row seats — every seminar felt like a pivotal anime episode.”'
  }
};

function loadUserState() {
  try {
    const parsed = JSON.parse(localStorage.getItem(STATE_KEY) || '{}');
    return {
      likes: parsed.likes || {},
      hypes: parsed.hypes || {},
      reposts: parsed.reposts || {}
    };
  } catch {
    return { likes: {}, hypes: {}, reposts: {} };
  }
}

function saveUserState() {
  localStorage.setItem(STATE_KEY, JSON.stringify(userState));
}

let activeFilter = 'all';
let memories = [...ANIME_CORE_MEMORIES];
let serverReactions = {};
let deletedIds = new Set();
let userState = loadUserState();

const memoryGrid = document.getElementById('memory-grid');
const memoryCountEl = document.getElementById('memory-count');
const toastEl = document.getElementById('toast-banner');
let toastTimer = null;

function showToast(msg) {
  toastEl.textContent = msg;
  toastEl.classList.add('show');
  if (toastTimer) clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toastEl.classList.remove('show'), 2200);
}

async function fetchPythonPhotos() {
  try {
    const res = await fetch('/api/photos');
    if (!res.ok) return;
    const data = await res.json();
    if (data.reactions && typeof data.reactions === 'object') {
      serverReactions = data.reactions;
    }
    if (Array.isArray(data.deletedIds)) {
      deletedIds = new Set(data.deletedIds);
    }
    if (Array.isArray(data.photos)) {
      const visibleCore = ANIME_CORE_MEMORIES.filter((m) => !deletedIds.has(m.id));
      memories = [...data.photos, ...visibleCore];
      renderMemories();
    }
  } catch {
    // Fallback gracefully to static memories if opened without Python backend
  }
}

function getEffectiveCounts(mem) {
  const srv = serverReactions[mem.id] || {};
  const baseLikes = mem.likes || 0;
  const baseHypes = mem.hypes || 80;
  const baseReposts = mem.reposts || 4;
  return {
    likes: baseLikes + (srv.likes || 0),
    hypes: baseHypes + (srv.hypes || 0),
    reposts: baseReposts + (srv.reposts || 0)
  };
}

function renderMemories() {
  let list = [...memories];

  // Compute top-3 hype ranks across all memories
  const rankedIds = [...memories]
    .sort((a, b) => getEffectiveCounts(b).hypes - getEffectiveCounts(a).hypes)
    .slice(0, 3)
    .map((m) => m.id);

  if (activeFilter === 'hyped') {
    list.sort((a, b) => getEffectiveCounts(b).hypes - getEffectiveCounts(a).hypes);
  } else if (activeFilter === 'reposted') {
    list = list.filter((m) => Boolean(userState.reposts[m.id]));
  } else if (activeFilter !== 'all') {
    list = list.filter((m) => m.category === activeFilter);
  }

  memoryCountEl.textContent = `${memories.length} Memories`;

  if (list.length === 0) {
    memoryGrid.innerHTML = `
      <div style="grid-column: 1 / -1; text-align: center; padding: 2.5rem; background: rgba(22,26,58,0.6); border-radius: 18px; border: 1px dashed rgba(255,179,198,0.3);">
        <p style="color: var(--sakura); font-weight: 700; margin-bottom: 0.4rem;">No memories in this filter yet!</p>
        <p style="color: var(--text-muted); font-size: 0.92rem;">Try clicking 🔁 Repost on a memory card or "＋ Add Memory" to upload a photo.</p>
      </div>
    `;
    return;
  }

  memoryGrid.innerHTML = list.map((m) => {
    const counts = getEffectiveCounts(m);
    const isLiked = Boolean(userState.likes[m.id]);
    const isHyped = (userState.hypes[m.id] || 0) > 0;
    const isReposted = Boolean(userState.reposts[m.id]);
    const rankIdx = rankedIds.indexOf(m.id);
    const rankBadge = rankIdx !== -1
      ? `<span class="hype-rank-badge">🔥 #${rankIdx + 1} HYPED</span>`
      : '';

    return `
      <article class="polaroid-card" data-card-id="${escapeAttr(m.id)}">
        <div class="polaroid-photo" data-lightbox="${escapeAttr(m.image)}" data-title="${escapeAttr(m.title)}" data-desc="${escapeAttr(m.caption)}">
          <img src="${escapeAttr(m.image)}" alt="${escapeAttr(m.title)}" loading="lazy" />
          <span class="polaroid-tag">${escapeHtml(m.tagLabel)}</span>
        </div>
        <h3 class="polaroid-title">${escapeHtml(m.title)}</h3>
        <p class="polaroid-caption">${escapeHtml(m.caption)}</p>
        <div class="polaroid-footer">
          <div class="polaroid-meta-row">
            <span>By ${escapeHtml(m.author || 'Nimesh Jain')}</span>
            ${rankBadge}
          </div>
          <div class="yt-action-bar">
            <button class="yt-btn ${isLiked ? 'liked' : ''}" type="button" data-action="like" data-id="${escapeAttr(m.id)}" title="Like memory">
              <span>${isLiked ? '👍' : '👍'}</span>
              <span>${counts.likes}</span>
            </button>
            <button class="yt-btn yt-btn-hype ${isHyped ? 'hyped' : ''}" type="button" data-action="hype" data-id="${escapeAttr(m.id)}" title="Hype this memory (+10 Hype points)">
              <span>⚡</span>
              <span>Hype ${counts.hypes}</span>
            </button>
            <button class="yt-btn yt-btn-repost ${isReposted ? 'reposted' : ''}" type="button" data-action="repost" data-id="${escapeAttr(m.id)}" title="Repost to Nimesh Jain feed">
              <span>🔁</span>
              <span>${isReposted ? 'Reposted' : 'Repost'} ${counts.reposts}</span>
            </button>
            <button class="yt-btn yt-btn-delete" type="button" data-action="delete" data-id="${escapeAttr(m.id)}" title="Delete this memory">
              <span>🗑️</span>
              <span>Delete</span>
            </button>
          </div>
        </div>
      </article>
    `;
  }).join('') + `
    <button class="add-memory-tile" type="button" id="tile-add-memory">
      <span class="add-memory-plus">＋</span>
      <strong>Add New Memory</strong>
      <span style="font-size: 0.82rem; color: var(--text-muted); text-align: center;">Upload a Bansal photo &amp; story</span>
    </button>
  `;
}

function escapeHtml(str) {
  return String(str)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;');
}

function escapeAttr(str) {
  return escapeHtml(str).replace(/'/g, '&#39;');
}

async function sendReactionToPython(id, action) {
  try {
    const res = await fetch('/api/react', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ id, action })
    });
    if (res.ok) {
      const data = await res.json();
      if (data.counts) {
        serverReactions[id] = data.counts;
      }
    }
  } catch {
    // Keep client reaction responsive even if server is offline
  }
}

function spawnHypePop(buttonEl) {
  const pop = document.createElement('span');
  pop.className = 'hype-float';
  pop.textContent = '+10 HYPE ⚡';
  buttonEl.appendChild(pop);
  setTimeout(() => pop.remove(), 860);
}

// Filter buttons
document.getElementById('filter-bar').addEventListener('click', (e) => {
  const btn = e.target.closest('button[data-filter]');
  if (!btn) return;
  activeFilter = btn.dataset.filter;
  document.querySelectorAll('#filter-bar .pill-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');
  renderMemories();
});

// YouTube-style Like / Hype / Repost + Lightbox clicks
document.addEventListener('click', async (e) => {
  const actionBtn = e.target.closest('button[data-action][data-id]');
  if (actionBtn) {
    const id = actionBtn.dataset.id;
    const kind = actionBtn.dataset.action;

    if (kind === 'like') {
      const nextLiked = !userState.likes[id];
      userState.likes[id] = nextLiked;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].likes = Math.max(0, (serverReactions[id].likes || 0) + (nextLiked ? 1 : -1));
      renderMemories();
      await sendReactionToPython(id, nextLiked ? 'like' : 'unlike');
      renderMemories();
      return;
    }

    if (kind === 'hype') {
      userState.hypes[id] = (userState.hypes[id] || 0) + 1;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].hypes = (serverReactions[id].hypes || 0) + 10;
      spawnHypePop(actionBtn);
      showToast('⚡ Hyped! +10 Hype points added');
      setTimeout(() => renderMemories(), 240);
      await sendReactionToPython(id, 'hype');
      return;
    }

    if (kind === 'repost') {
      const nextReposted = !userState.reposts[id];
      userState.reposts[id] = nextReposted;
      saveUserState();
      if (!serverReactions[id]) serverReactions[id] = { likes: 0, hypes: 0, reposts: 0 };
      serverReactions[id].reposts = Math.max(0, (serverReactions[id].reposts || 0) + (nextReposted ? 1 : -1));
      showToast(nextReposted ? '🔁 Reposted to Nimesh Jain’s memory feed!' : 'Removed repost');
      renderMemories();
      await sendReactionToPython(id, nextReposted ? 'repost' : 'unrepost');
      renderMemories();
      return;
    }

    if (kind === 'delete') {
      if (!window.confirm('Delete this memory from your Bansal wall?')) return;
      deletedIds.add(id);
      memories = memories.filter((m) => m.id !== id);
      renderMemories();
      try {
        await fetch('/api/delete', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ id })
        });
      } catch {
        // Ignore if offline
      }
      showToast('🗑️ Memory deleted');
      return;
    }
  }

  const tileAdd = e.target.closest('#tile-add-memory');
  if (tileAdd) {
    addModal.classList.add('open');
    addModal.setAttribute('aria-hidden', 'false');
    return;
  }

  const trigger = e.target.closest('[data-lightbox]');
  if (trigger) {
    openLightbox(
      trigger.dataset.lightbox,
      trigger.dataset.title || 'Bansal Memory',
      trigger.dataset.desc || ''
    );
  }
});

// Reality <-> Anime Slider + Scene Switcher (Canteen / Auditorium)
const compareRange = document.getElementById('compare-range');
const compareAnimeWrap = document.getElementById('compare-anime-wrap');
const compareDivider = document.getElementById('compare-divider');
const compareHandle = document.getElementById('compare-handle');
const compareRealImg = document.getElementById('compare-real-img');
const compareAnimeImg = document.getElementById('compare-anime-img');
const sceneTag = document.getElementById('scene-tag');
const sceneTitle = document.getElementById('scene-title');
const sceneDesc = document.getElementById('scene-desc');
const sceneQuote = document.getElementById('scene-quote');

function setSplitPercent(pct) {
  const clamped = Math.max(0, Math.min(100, Number(pct)));
  compareRange.value = clamped;
  compareAnimeWrap.style.clipPath = `inset(0 0 0 ${clamped}%)`;
  compareDivider.style.left = `${clamped}%`;
  compareHandle.style.left = `${clamped}%`;
}

compareRange.addEventListener('input', (e) => {
  setSplitPercent(e.target.value);
  document.querySelectorAll('#split-presets .pill-btn').forEach((b) => b.classList.remove('active'));
});

document.querySelectorAll('#split-presets .pill-btn').forEach((btn) => {
  btn.addEventListener('click', () => {
    document.querySelectorAll('#split-presets .pill-btn').forEach((b) => b.classList.remove('active'));
    btn.classList.add('active');
    setSplitPercent(btn.dataset.split);
  });
});

document.getElementById('scene-switch').addEventListener('click', (e) => {
  const btn = e.target.closest('button[data-scene]');
  if (!btn) return;
  const scene = SCENES[btn.dataset.scene];
  if (!scene) return;

  document.querySelectorAll('#scene-switch .pill-btn').forEach((b) => b.classList.remove('active'));
  btn.classList.add('active');

  compareRealImg.src = scene.real;
  compareAnimeImg.src = scene.anime;
  sceneTag.textContent = scene.tag;
  sceneTitle.textContent = scene.title;
  sceneDesc.textContent = scene.desc;
  sceneQuote.textContent = scene.quote;
  setSplitPercent(52);
});

setSplitPercent(52);

// Add Memory Modal -> POST to Python `/api/upload`
const addModal = document.getElementById('add-modal');
const memoryForm = document.getElementById('memory-form');

document.getElementById('open-add-modal').addEventListener('click', () => {
  addModal.classList.add('open');
  addModal.setAttribute('aria-hidden', 'false');
});

document.getElementById('wall-add-btn').addEventListener('click', () => {
  addModal.classList.add('open');
  addModal.setAttribute('aria-hidden', 'false');
});

const wallDeleteModeBtn = document.getElementById('wall-delete-mode-btn');
wallDeleteModeBtn.addEventListener('click', () => {
  const active = memoryGrid.classList.toggle('delete-mode');
  wallDeleteModeBtn.classList.toggle('active', active);
  wallDeleteModeBtn.textContent = active ? '✓ Done Deleting' : '🗑️ Delete Memory';
  showToast(active ? 'Click Delete on any memory card to remove it' : 'Delete mode off');
});

document.getElementById('wall-restore-btn').addEventListener('click', async () => {
  deletedIds.clear();
  try {
    await fetch('/api/restore', { method: 'POST' });
    await fetchPythonPhotos();
  } catch {
    memories = [...ANIME_CORE_MEMORIES];
    renderMemories();
  }
  showToast('↺ Restored default Bansal memories');
});

document.getElementById('close-add-modal').addEventListener('click', () => {
  addModal.classList.remove('open');
  addModal.setAttribute('aria-hidden', 'true');
});

addModal.addEventListener('click', (e) => {
  if (e.target === addModal) {
    addModal.classList.remove('open');
    addModal.setAttribute('aria-hidden', 'true');
  }
});

function readFileAsDataURL(file) {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => resolve(reader.result);
    reader.onerror = reject;
    reader.readAsDataURL(file);
  });
}

memoryForm.addEventListener('submit', async (e) => {
  e.preventDefault();
  const title = document.getElementById('mem-title').value.trim();
  const category = document.getElementById('mem-category').value;
  const author = document.getElementById('mem-author').value.trim() || 'Nimesh Jain';
  const caption = document.getElementById('mem-caption').value.trim();
  const fileInput = document.getElementById('mem-photo');

  let imageData = null;
  if (fileInput.files && fileInput.files[0]) {
    try {
      imageData = await readFileAsDataURL(fileInput.files[0]);
    } catch {
      imageData = null;
    }
  }

  try {
    const res = await fetch('/api/upload', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ title, category, author, caption, imageData })
    });
    if (res.ok) {
      await fetchPythonPhotos();
      showToast('✨ Memory saved to Python archive!');
    }
  } catch {
    // Ignore if offline
  }

  memoryForm.reset();
  document.getElementById('mem-author').value = 'Nimesh Jain';
  addModal.classList.remove('open');
  addModal.setAttribute('aria-hidden', 'true');
  document.getElementById('memories').scrollIntoView({ behavior: 'smooth' });
});

// Lightbox
const lightboxModal = document.getElementById('lightbox-modal');
const lightboxImg = document.getElementById('lightbox-img');
const lightboxTitle = document.getElementById('lightbox-title');
const lightboxDesc = document.getElementById('lightbox-desc');

function openLightbox(src, title, desc) {
  lightboxImg.src = src;
  lightboxTitle.textContent = title;
  lightboxDesc.textContent = desc;
  lightboxModal.classList.add('open');
  lightboxModal.setAttribute('aria-hidden', 'false');
}

function closeLightbox() {
  lightboxModal.classList.remove('open');
  lightboxModal.setAttribute('aria-hidden', 'true');
}

document.getElementById('close-lightbox').addEventListener('click', closeLightbox);
document.getElementById('lightbox-max-btn').addEventListener('click', () => {
  const box = document.getElementById('lightbox-box');
  box.classList.toggle('max-lightbox');
  const isMax = box.classList.contains('max-lightbox');
  document.getElementById('lightbox-max-btn').textContent = isMax ? '🗗 Normal' : '⛶ Max View';
});
lightboxModal.addEventListener('click', (e) => {
  if (e.target === lightboxModal) closeLightbox();
});
document.addEventListener('keydown', (e) => {
  if (e.key === 'Escape') {
    closeLightbox();
    addModal.classList.remove('open');
  }
});

// Maximize / Fullscreen Mode
const maximizeToggle = document.getElementById('maximize-toggle');
const maximizeLabel = document.getElementById('maximize-label');

function setMaximizeMode(enable) {
  document.body.classList.toggle('max-mode', enable);
  maximizeToggle.classList.toggle('active', enable);
  maximizeLabel.textContent = enable ? 'Exit Max' : 'Maximize';

  if (enable && !document.fullscreenElement && document.documentElement.requestFullscreen) {
    document.documentElement.requestFullscreen().catch(() => {});
  } else if (!enable && document.fullscreenElement && document.exitFullscreen) {
    document.exitFullscreen().catch(() => {});
  }
}

maximizeToggle.addEventListener('click', () => {
  const next = !document.body.classList.contains('max-mode');
  setMaximizeMode(next);
  showToast(next ? '⛶ Maximum Cinema View On' : 'Returned to standard width');
});

// Sakura Petals Canvas Animation
const canvas = document.getElementById('sakura-canvas');
const ctx = canvas.getContext('2d');
let sakuraEnabled = true;
const petals = [];

function resizeCanvas() {
  canvas.width = window.innerWidth;
  canvas.height = window.innerHeight;
}
window.addEventListener('resize', resizeCanvas);
resizeCanvas();

function createPetal() {
  return {
    x: Math.random() * canvas.width,
    y: Math.random() * -canvas.height,
    size: 6 + Math.random() * 8,
    speedY: 0.7 + Math.random() * 1.4,
    speedX: -0.4 + Math.random() * 0.9,
    rot: Math.random() * Math.PI * 2,
    rotSpeed: (Math.random() - 0.5) * 0.03,
    alpha: 0.35 + Math.random() * 0.45
  };
}

function setSakuraCount(target) {
  while (petals.length < target) {
    const p = createPetal();
    p.y = Math.random() * canvas.height;
    petals.push(p);
  }
  if (petals.length > target) {
    petals.length = target;
  }
}

setSakuraCount(34);

function animateSakura() {
  ctx.clearRect(0, 0, canvas.width, canvas.height);
  if (sakuraEnabled) {
    for (const p of petals) {
      p.y += p.speedY;
      p.x += p.speedX + Math.sin(p.y * 0.012) * 0.45;
      p.rot += p.rotSpeed;

      if (p.y > canvas.height + 20) {
        p.y = -20;
        p.x = Math.random() * canvas.width;
      }

      ctx.save();
      ctx.translate(p.x, p.y);
      ctx.rotate(p.rot);
      ctx.globalAlpha = p.alpha;
      ctx.fillStyle = '#ffb3c6';
      ctx.beginPath();
      ctx.ellipse(0, 0, p.size, p.size * 0.55, 0, 0, Math.PI * 2);
      ctx.fill();
      ctx.restore();
    }
  }
  requestAnimationFrame(animateSakura);
}
animateSakura();

const sakuraToggle = document.getElementById('sakura-toggle');
const sakuraLabel = document.getElementById('sakura-label');
sakuraToggle.addEventListener('click', () => {
  sakuraEnabled = !sakuraEnabled;
  sakuraToggle.classList.toggle('active', sakuraEnabled);
  sakuraLabel.textContent = sakuraEnabled ? 'Sakura: On' : 'Sakura: Off';
});

// Multi-Track Web Audio Anime Music Player + Volume & MAX Mode
let audioCtx = null;
let masterGain = null;
let stepTimer = null;
let musicPlaying = false;
let stepIdx = 0;

const musicToggle = document.getElementById('music-toggle');
const musicLabel = document.getElementById('music-label');
const dockPlayBtn = document.getElementById('dock-play-btn');
const trackSelect = document.getElementById('track-select');
const eqBars = document.getElementById('eq-bars');
const volumeSlider = document.getElementById('volume-slider');
const maxVibeBtn = document.getElementById('max-vibe-btn');

const ANIME_TRACKS = {
  sakura: {
    tempoMs: 420,
    chords: [
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [220.00, 261.63, 329.63, 392.00], // Am7
      [174.61, 220.00, 261.63, 329.63], // Fmaj7
      [196.00, 246.94, 293.66, 392.00]  // G6
    ],
    melody: [523.25, 659.25, 587.33, 523.25, 440.00, 523.25, 659.25, 783.99]
  },
  canteen: {
    tempoMs: 460,
    chords: [
      [293.66, 349.23, 440.00, 523.25], // Dm7
      [196.00, 246.94, 293.66, 349.23], // G7
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [220.00, 261.63, 329.63, 392.00]  // Am7
    ],
    melody: [587.33, 523.25, 440.00, 392.00, 440.00, 523.25, 587.33, 659.25]
  },
  coding: {
    tempoMs: 320,
    chords: [
      [220.00, 261.63, 329.63, 392.00], // Am7
      [174.61, 220.00, 261.63, 349.23], // Fmaj7
      [261.63, 329.63, 392.00, 493.88], // Cmaj7
      [196.00, 246.94, 293.66, 392.00]  // G
    ],
    melody: [440.00, 523.25, 659.25, 783.99, 659.25, 523.25, 587.33, 659.25]
  }
};

function ensureAudio() {
  if (!audioCtx) {
    audioCtx = new (window.AudioContext || window.webkitAudioContext)();
    masterGain = audioCtx.createGain();
    masterGain.gain.value = (Number(volumeSlider.value) / 100) * 0.45;
    masterGain.connect(audioCtx.destination);
  }
  if (audioCtx.state === 'suspended') {
    audioCtx.resume();
  }
}

function playNote(freq, duration, type, peakGain, when) {
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = type;
  osc.frequency.setValueAtTime(freq, when);
  gain.gain.setValueAtTime(0.0001, when);
  gain.gain.exponentialRampToValueAtTime(peakGain, when + 0.04);
  gain.gain.exponentialRampToValueAtTime(0.0001, when + duration);
  osc.connect(gain);
  gain.connect(masterGain);
  osc.start(when);
  osc.stop(when + duration + 0.05);
}

function playSoftKick(when) {
  const osc = audioCtx.createOscillator();
  const gain = audioCtx.createGain();
  osc.type = 'sine';
  osc.frequency.setValueAtTime(115, when);
  osc.frequency.exponentialRampToValueAtTime(42, when + 0.14);
  gain.gain.setValueAtTime(0.32, when);
  gain.gain.exponentialRampToValueAtTime(0.0001, when + 0.18);
  osc.connect(gain);
  gain.connect(masterGain);
  osc.start(when);
  osc.stop(when + 0.2);
}

function playMusicStep() {
  if (!audioCtx || !musicPlaying) return;
  const track = ANIME_TRACKS[trackSelect.value] || ANIME_TRACKS.sakura;
  const now = audioCtx.currentTime;
  const barStep = stepIdx % 8;

  if (barStep === 0) {
    const chord = track.chords[Math.floor(stepIdx / 8) % track.chords.length];
    chord.forEach((f, i) => {
      playNote(f, (track.tempoMs / 1000) * 7.2, i % 2 === 0 ? 'triangle' : 'sine', 0.14, now + i * 0.025);
    });
    // Warm sub bass root
    playNote(chord[0] / 2, (track.tempoMs / 1000) * 6.5, 'sine', 0.22, now);
  }

  if (barStep % 4 === 0) {
    playSoftKick(now);
  }

  if (barStep % 2 === 1 || Math.random() > 0.35) {
    const melFreq = track.melody[(stepIdx + Math.floor(stepIdx / 8)) % track.melody.length];
    playNote(melFreq, (track.tempoMs / 1000) * 1.4, 'sine', 0.11, now);
  }

  stepIdx++;
}

function syncMusicUI() {
  musicToggle.classList.toggle('active', musicPlaying);
  musicLabel.textContent = musicPlaying ? 'Music: On' : 'Music: Off';
  dockPlayBtn.textContent = musicPlaying ? '❚❚' : '▶';
  eqBars.classList.toggle('playing', musicPlaying);
}

function startMusic() {
  ensureAudio();
  if (stepTimer) clearInterval(stepTimer);
  const track = ANIME_TRACKS[trackSelect.value] || ANIME_TRACKS.sakura;
  musicPlaying = true;
  syncMusicUI();
  playMusicStep();
  stepTimer = setInterval(playMusicStep, track.tempoMs);
}

function stopMusic() {
  musicPlaying = false;
  if (stepTimer) clearInterval(stepTimer);
  stepTimer = null;
  syncMusicUI();
}

function toggleMusic() {
  if (musicPlaying) {
    stopMusic();
  } else {
    startMusic();
    showToast(`🎵 Playing: ${trackSelect.options[trackSelect.selectedIndex].text}`);
  }
}

musicToggle.addEventListener('click', toggleMusic);
dockPlayBtn.addEventListener('click', toggleMusic);

trackSelect.addEventListener('change', () => {
  stepIdx = 0;
  if (musicPlaying) {
    startMusic();
    showToast(`🎵 Switched to ${trackSelect.options[trackSelect.selectedIndex].text}`);
  }
});

volumeSlider.addEventListener('input', () => {
  const val = Number(volumeSlider.value);
  if (masterGain && audioCtx) {
    masterGain.gain.setTargetAtTime((val / 100) * 0.45, audioCtx.currentTime, 0.04);
  }
  maxVibeBtn.classList.toggle('active', val === 100);
});

maxVibeBtn.addEventListener('click', () => {
  const activating = !maxVibeBtn.classList.contains('active');
  if (activating) {
    volumeSlider.value = 100;
    if (masterGain && audioCtx) {
      masterGain.gain.setTargetAtTime(0.45, audioCtx.currentTime, 0.04);
    }
    sakuraEnabled = true;
    sakuraToggle.classList.add('active');
    sakuraLabel.textContent = 'Sakura: Max';
    setSakuraCount(90);
    setMaximizeMode(true);
    if (!musicPlaying) startMusic();
    maxVibeBtn.classList.add('active');
    showToast('⚡ MAX MODE: Fullscreen, 100% Volume & Sakura Storm!');
  } else {
    volumeSlider.value = 85;
    if (masterGain && audioCtx) {
      masterGain.gain.setTargetAtTime(0.85 * 0.45, audioCtx.currentTime, 0.04);
    }
    sakuraLabel.textContent = 'Sakura: On';
    setSakuraCount(34);
    setMaximizeMode(false);
    maxVibeBtn.classList.remove('active');
    showToast('Returned to standard vibe');
  }
});

// Initial render + Python `/api/photos` fetch
renderMemories();
fetchPythonPhotos();

</script>
</body>
</html>
"""

class BansalMemoriesHandler(SimpleHTTPRequestHandler):
    """HTTP handler serving static files plus Python `/api/photos` and `/api/upload`."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_html(self, content: str, status: int = HTTPStatus.OK) -> None:
        body = content.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = self.path.split("?", 1)[0]
        if route in {"/", "/index.html"}:
            self.send_html(HTML_PAGE)
            return
        if route == "/api/photos":
            self.send_json(
                {
                    "photos": build_photo_catalog(),
                    "reactions": load_reactions(),
                    "deletedIds": load_deleted_ids(),
                }
            )
            return
        if route == "/api/reactions":
            self.send_json({"reactions": load_reactions()})
            return
        super().do_GET()

    def do_POST(self) -> None:
        route = self.path.split("?", 1)[0]
        if route == "/api/react":
            self.handle_react()
            return
        if route == "/api/delete":
            self.handle_delete()
            return
        if route == "/api/restore":
            save_deleted_ids([])
            self.send_json({"ok": True})
            return
        if route != "/api/upload":
            self.send_json({"error": "Not found"}, status=HTTPStatus.NOT_FOUND)
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length)
            payload = json.loads(raw.decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid JSON payload"}, status=HTTPStatus.BAD_REQUEST)
            return

        title = str(payload.get("title", "")).strip()
        caption = str(payload.get("caption", "")).strip()
        category = str(payload.get("category", "custom")).strip() or "custom"
        author = str(payload.get("author", "Nimesh Jain")).strip() or "Nimesh Jain"
        image_data = payload.get("imageData")

        if not title or not caption:
            self.send_json(
                {"error": "Title and caption are required."},
                status=HTTPStatus.BAD_REQUEST,
            )
            return

        rel_image = "assets/anime-campus-hero.jpg"
        if isinstance(image_data, str) and image_data.startswith("data:image/"):
            header, _, b64_part = image_data.partition(",")
            ext = ".png"
            if "jpeg" in header or "jpg" in header:
                ext = ".jpg"
            elif "webp" in header:
                ext = ".webp"
            filename = f"upload-{int(time.time() * 1000)}{ext}"
            PHOTOS_DIR.mkdir(parents=True, exist_ok=True)
            (PHOTOS_DIR / filename).write_bytes(base64.b64decode(b64_part))
            rel_image = f"assets/bansal-photos/{filename}"

        new_item = {
            "id": f"py-upload-{int(time.time() * 1000)}",
            "title": title,
            "category": category,
            "tagLabel": f"{category.upper()} • BANSAL",
            "author": author,
            "image": rel_image,
            "caption": caption,
            "likes": 1,
            "source": "python-upload",
        }

        existing = load_saved_metadata()
        existing.insert(0, new_item)
        save_metadata(existing)
        self.send_json({"ok": True, "photo": new_item}, status=HTTPStatus.CREATED)

    def handle_react(self) -> None:
        """Handle YouTube-style like, hype, and repost actions."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid JSON payload"}, status=HTTPStatus.BAD_REQUEST)
            return

        memory_id = str(payload.get("id", "")).strip()
        action = str(payload.get("action", "")).strip()
        if not memory_id or action not in {"like", "unlike", "hype", "repost", "unrepost"}:
            self.send_json({"error": "Invalid id or action"}, status=HTTPStatus.BAD_REQUEST)
            return

        reactions = load_reactions()
        entry = reactions.setdefault(memory_id, {"likes": 0, "hypes": 0, "reposts": 0})
        if action == "like":
            entry["likes"] = entry.get("likes", 0) + 1
        elif action == "unlike":
            entry["likes"] = max(0, entry.get("likes", 0) - 1)
        elif action == "hype":
            entry["hypes"] = entry.get("hypes", 0) + 10
        elif action == "repost":
            entry["reposts"] = entry.get("reposts", 0) + 1
        elif action == "unrepost":
            entry["reposts"] = max(0, entry.get("reposts", 0) - 1)

        save_reactions(reactions)
        self.send_json({"ok": True, "id": memory_id, "counts": entry})

    def handle_delete(self) -> None:
        """Delete an uploaded or curated memory by ID."""
        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
        except (ValueError, json.JSONDecodeError):
            self.send_json({"error": "Invalid JSON payload"}, status=HTTPStatus.BAD_REQUEST)
            return

        memory_id = str(payload.get("id", "")).strip()
        if not memory_id:
            self.send_json({"error": "Memory id is required"}, status=HTTPStatus.BAD_REQUEST)
            return

        saved = load_saved_metadata()
        remaining: list[dict] = []
        removed_upload = False
        for item in saved:
            if item.get("id") == memory_id:
                removed_upload = True
                img_rel = str(item.get("image", ""))
                if img_rel.startswith("assets/bansal-photos/upload-"):
                    candidate = (ROOT_DIR / img_rel).resolve()
                    if candidate.parent == PHOTOS_DIR.resolve() and candidate.exists():
                        candidate.unlink(missing_ok=True)
                continue
            remaining.append(item)

        if removed_upload:
            save_metadata(remaining)
        else:
            deleted = load_deleted_ids()
            if memory_id not in deleted:
                deleted.append(memory_id)
                save_deleted_ids(deleted)

        self.send_json({"ok": True, "deletedId": memory_id})


def main(port: int | None = None) -> None:
    env_port = os.environ.get("PORT")
    start_port = port if port is not None else int(env_port or 5500)
    host = "0.0.0.0" if env_port else "127.0.0.1"
    handler = partial(BansalMemoriesHandler, directory=str(ROOT_DIR))
    ThreadingHTTPServer.allow_reuse_address = False
    server = None
    for candidate in range(start_port, start_port + 20):
        try:
            server = ThreadingHTTPServer((host, candidate), handler)
            start_port = candidate
            break
        except OSError:
            continue
    if server is None:
        raise RuntimeError("No free port found")
    print(f"Serving Nimesh Jain Bansal Memories at http://{host}:{start_port}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
