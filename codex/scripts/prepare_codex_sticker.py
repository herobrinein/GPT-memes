#!/usr/bin/env python3
"""Prepare one existing sticker as a workspace PNG, without changing its bytes."""
import argparse
import base64
import hashlib
import json
import os
import re
import struct
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MAX_PNG_BYTES = 5 * 1024 * 1024


def load_json(path):
    if path.stat().st_size > 8 * 1024 * 1024:
        raise ValueError("Sticker resource is too large")
    return json.loads(path.read_text(encoding="utf-8"))



def markdown_outputs(destination, label, emoji):
    """Return a file link and an image node using the actual local path."""
    display_label = emoji + " " + label
    escaped_label = display_label.replace("\\", "\\\\").replace("[", "\\[").replace("]", "\\]").replace("\n", " ")
    target = destination.as_posix()
    link_target = "<" + target + ">" if any(c in target for c in " ()") else target
    return ("[" + escaped_label + "](" + link_target + ")",
            "![" + escaped_label + "](<" + target + ">)")


def prepare(sticker_id, output_dir, source_root=ROOT, source_json=None):
    if not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", sticker_id) or len(sticker_id) > 64:
        raise ValueError("Invalid sticker id")
    source_root = Path(source_root).resolve()
    row = None
    for catalog in (source_root / "references/catalog.json",
                    source_root / "skills/expressive-chat/references/catalog.json"):
        if catalog.is_file():
            row = next((r for r in load_json(catalog)["stickers"] if r["id"] == sticker_id), None)
            if row is None:
                raise ValueError("Sticker id is not in the bundled catalog")
            break
    png = source_root / "assets/stickers" / (sticker_id + ".png")
    if source_json is None and png.is_file():
        if png.stat().st_size > MAX_PNG_BYTES:
            raise ValueError("Sticker PNG is too large")
        raw = png.read_bytes()
    else:
        if source_json is None:
            candidates = (source_root / "references/stickers" / (sticker_id + ".json"),
                          source_root / "skills/expressive-chat/references/stickers" / (sticker_id + ".json"))
            source_json = next((p for p in candidates if p.is_file()), None)
        if source_json is None:
            raise ValueError("No bundled PNG or single-sticker JSON is available")
        resource = load_json(Path(source_json))
        if resource.get("id") != sticker_id or resource.get("mime_type") != "image/png":
            raise ValueError("Single-sticker resource does not match the requested PNG")
        raw = base64.b64decode(resource["png_base64"], validate=True)
        row = resource if row is None else row
    if len(raw) > MAX_PNG_BYTES or len(raw) < 33 or raw[:8] != b"\x89PNG\r\n\x1a\n" or raw[12:16] != b"IHDR":
        raise ValueError("Resource is not a supported PNG")
    width, height = struct.unpack(">II", raw[16:24])
    if not (1 <= width <= 4096 and 1 <= height <= 4096):
        raise ValueError("PNG dimensions are outside the supported range")
    if row is not None and (row.get("width"), row.get("height")) != (width, height):
        raise ValueError("PNG dimensions do not match the catalog")
    if row and row.get("sha256") and hashlib.sha256(raw).hexdigest() != row["sha256"]:
        raise ValueError("PNG hash does not match the catalog")
    output_dir = Path(output_dir).resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(prefix="gpt-sticker-" + sticker_id + "-", suffix=".png", dir=output_dir)
    destination = Path(name)
    try:
        with os.fdopen(fd, "wb") as out:
            out.write(raw)
        destination.chmod(0o644)
        if hashlib.sha256(destination.read_bytes()).digest() != hashlib.sha256(raw).digest():
            raise OSError("Prepared PNG does not match its source")
    except Exception:
        destination.unlink(missing_ok=True)
        raise
    label = row.get("label", sticker_id) if row else sticker_id
    emoji = row.get("emoji", "🙂") if row else "🙂"
    link_markdown, image_markdown = markdown_outputs(destination, label, emoji)
    return {"id": sticker_id, "label": label, "emoji": emoji, "width": width, "height": height,
            "file_path": str(destination), "sha256": hashlib.sha256(raw).hexdigest(),
            "delivery_status": "prepared", "markdown": link_markdown, "image_markdown": image_markdown,
            "reply_markdown": image_markdown + "\n\n" + link_markdown}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--id", required=True)
    parser.add_argument("--output-dir", type=Path, default=Path.cwd() / "artifacts")
    parser.add_argument("--source-root", type=Path, default=ROOT)
    parser.add_argument("--source-json", type=Path)
    args = parser.parse_args()
    try:
        result = prepare(args.id, args.output_dir, args.source_root, args.source_json)
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(1, str(error) + "\n")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
