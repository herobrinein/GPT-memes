#!/usr/bin/env python3
"""Check out one pinned public gallery and verify all PNGs before packaging."""
import argparse
import hashlib
import json
import re
import struct
import subprocess
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LOCK = ROOT / "gallery.lock.json"
INDEX = ROOT / "plugin/skills/expressive-chat/references/catalog.json"
WORKER = ROOT / "worker/src"
CACHE = ROOT / ".cache/stickers"
FIELDS = ("id", "label", "mood", "emoji", "usage", "width", "height", "sha256")
REPO = re.compile(r"[A-Za-z0-9][A-Za-z0-9-]*/[A-Za-z0-9][A-Za-z0-9._-]*")
ID = re.compile(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*")
MOODS = {"happy", "thinking", "comfort", "working", "confused", "done", "angry", "sad"}


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2) + "\n"


def prefix(lock):
    repo, commit = lock["repository"], lock["commit"]
    if not REPO.fullmatch(repo) or not re.fullmatch("[a-f0-9]{40}", commit):
        raise ValueError("Expected owner/repository and a full Git SHA")
    return f"https://raw.githubusercontent.com/{repo}/{commit}/stickers/"


def verify_png(row, raw):
    if not (33 <= len(raw) <= 449980 and raw[:8] == b"\x89PNG\r\n\x1a\n"
            and raw[12:16] == b"IHDR" and raw[-8:-4] == b"IEND"
            and struct.unpack(">IIBB", raw[16:26]) == (384, 384, 8, 6)
            and row["width"] == row["height"] == 384):
        raise ValueError("Expected a compact 384 x 384 RGBA PNG: " + row["id"])
    if hashlib.sha256(raw).hexdigest() != row["sha256"]:
        raise ValueError("PNG digest mismatch: " + row["id"])


def validate(rows):
    ids = set()
    for row in rows:
        key = row["id"]
        if not ID.fullmatch(key) or len(key) > 64 or key in ids:
            raise ValueError("Duplicate or invalid ID: " + key)
        if row["mood"] not in MOODS or not all(isinstance(row[k], str) and row[k].strip()
                                              for k in ("label", "emoji", "usage")):
            raise ValueError("Invalid sticker metadata: " + key)
        ids.add(key)
    if not ids:
        raise ValueError("Empty gallery")
    return ids


def checked_catalog():
    """Require matching skill, Worker and release inputs, including cached PNGs."""
    prefix_url = prefix(read(LOCK))
    skill = read(INDEX)["stickers"]
    service = read(WORKER / "catalog.json")
    if validate(skill) != validate(service):
        raise ValueError("IDs differ across catalogs")
    if f"const PREFIX = '{prefix_url}';" not in (WORKER / "github-source.mjs").read_text(encoding="utf-8"):
        raise ValueError("Worker source URL does not match gallery.lock.json")
    for row, item in zip(skill, service):
        key = row["id"]
        if any(row[k] != item[k] for k in FIELDS[:5]) or item["imageUrl"] != prefix_url + key + ".png":
            raise ValueError("Catalog mismatch: " + key)
        verify_png(item, (CACHE / (key + ".png")).read_bytes())
    return skill, service


def synchronize(source, lock, update):
    base = prefix(lock)
    gallery = read(source / "catalog.json")
    items = gallery["stickers"]
    incoming = validate(items)
    old = {s["id"]: s for s in read(INDEX)["stickers"]}
    if old.keys() - incoming:
        raise ValueError("Would remove existing IDs: " + str(sorted(old.keys() - incoming)))
    sums = (source / "SHA256SUMS").read_text(encoding="utf-8").splitlines()
    if sorted(sums) != sorted(f"{r['sha256']}  {r['image_path']}" for r in items):
        raise ValueError("SHA256SUMS and catalog.json disagree")
    local_rows, online_rows, pngs = [], [], {}
    for item in items:
        key = item["id"]
        if item["image_path"] != f"stickers/{key}.png":
            raise ValueError("Invalid sticker path: " + key)
        path = source / item["image_path"]
        if path.is_symlink() or path.resolve().parent != source.resolve() / "stickers":
            raise ValueError("Unexpected image location: " + key)
        raw = path.read_bytes()
        verify_png(item, raw)
        pngs[key] = raw
        meta = dict(old.get(key, dict(caption=item["label"], keywords=[item["label"]], kaomoji=item["emoji"])))
        meta.update({k: item[k] for k in FIELDS[:5]})
        local_rows.append(meta)
        online_rows.append({**{k: item[k] for k in FIELDS}, "imageUrl": base + key + ".png"})
    lock["artwork_version"] = gallery["artwork_version"]
    module = WORKER / "github-source.mjs"
    js, count = re.subn(r"^const PREFIX = .*;$", f"const PREFIX = '{base}';",
                        module.read_text(encoding="utf-8"), flags=re.M)
    if count != 1:
        raise ValueError("Missing Worker image prefix")
    targets = {LOCK: dump(lock), INDEX: dump({"stickers": local_rows}),
               WORKER / "catalog.json": dump(online_rows), module: js}
    readme = ROOT / "README.md"
    original = readme.read_text(encoding="utf-8")
    count = len(local_rows)
    display = original.replace(prefix(read(LOCK)), base)
    display = re.sub(r"(badge/Stickers-)\d+", lambda m: m[1] + str(count), display)
    display = re.sub(r"\d+ 张(透明 PNG|贴纸)", lambda m: str(count) + " 张" + m[1], display)
    targets[readme] = display
    changed = [path for path, data in targets.items() if path.read_text(encoding="utf-8") != data]
    if changed and not update:
        raise ValueError("Source differs from pin. Review before using --update: " +
                         ", ".join(str(f.relative_to(ROOT)) for f in changed))
    for path in changed:
        path.write_bytes(targets[path].encode())
    CACHE.mkdir(parents=True, exist_ok=True)
    for key, raw in pngs.items():
        (CACHE / (key + ".png")).write_bytes(raw)
    checked_catalog()
    print(f"Verified {len(pngs)} images at {lock['commit']}. Updated {len(changed)} source files.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--local", type=Path, help="Read a gallery checkout without network access")
    parser.add_argument("--update", action="store_true", help="Write reviewed catalog and pin changes")
    parser.add_argument("--commit", help="New gallery commit SHA, requires --update")
    parser.add_argument("--repository", help="New public owner/repo, requires --update --commit")
    args = parser.parse_args()
    lock = read(LOCK)
    if (args.commit and not args.update) or (args.repository and not args.commit):
        parser.error("changing the pin requires --update --commit")
    if args.commit:
        lock["commit"] = args.commit
    if args.repository:
        lock["repository"] = args.repository
    prefix(lock)
    if args.local:
        if args.update:
            parser.error("publish the new gallery commit before --update")
        synchronize(args.local, lock, False)
        return
    with tempfile.TemporaryDirectory(prefix="gpt-memes-") as folder:
        url = "https://github.com/" + lock["repository"] + ".git"
        def git(*argv):
            subprocess.run(["git", *argv], cwd=folder, check=True)
        git("init", "--quiet")
        git("fetch", "--quiet", "--depth=1", "--no-tags", url, lock["commit"])
        git("checkout", "--quiet", lock["commit"], "--", "catalog.json", "SHA256SUMS", "stickers/")
        synchronize(Path(folder), lock, args.update)


if __name__ == "__main__":
    main()
