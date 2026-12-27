#!/usr/bin/env python3
"""Refresh catalog hashes in a separate local gallery checkout, never push."""
import argparse
import hashlib
import re
from pathlib import Path
from sync_gallery import dump, read, validate, verify_png


def index(folder, version):
    if not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("Expected a version such as 0.6.1")
    path = folder / "catalog.json"
    doc = read(path)
    rows = doc["stickers"]
    ids = validate(rows)
    stickers = folder / "stickers"
    if stickers.is_symlink() or any(p.is_symlink() for p in stickers.glob("*.png")):
        raise ValueError("Use a plain gallery directory and regular PNG files")
    if {p.stem for p in stickers.glob("*.png")} != ids:
        raise ValueError("Check for missing or unlisted PNG files")
    sums = []
    for row in rows:
        name = "stickers/" + row["id"] + ".png"
        raw = (folder / name).read_bytes()
        sha = hashlib.sha256(raw).hexdigest()
        row.update(image_path=name, width=384, height=384, sha256=sha)
        verify_png(row, raw)
        sums.append(f"{sha}  {name}\n")
    doc["artwork_version"] = version
    path.write_bytes(dump(doc).encode())
    (folder / "SHA256SUMS").write_bytes("".join(sums).encode())
    print(f"Indexed {len(rows)} PNGs for gallery {version}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    parser.add_argument("--version", required=True)
    args = parser.parse_args()
    index(args.folder, args.version)
