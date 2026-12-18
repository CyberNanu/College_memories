"""Python localhost server & Bansal photo archive API for Nimesh Jain.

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


class BansalMemoriesHandler(SimpleHTTPRequestHandler):
    """HTTP handler serving static files plus Python `/api/photos` and `/api/upload`."""

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def send_json(self, payload: object, status: int = HTTPStatus.OK) -> None:
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        route = self.path.split("?", 1)[0]
        if route in {"/", "/index.html"} and not (ROOT_DIR / "index.html").exists() and (ROOT_DIR / "app.html").exists():
            self.path = "/app.html"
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
