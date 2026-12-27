#!/usr/bin/env python3
"""Select a bundled reaction by mood/keywords; Python standard library only."""
import argparse
import json
import random
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "skills/expressive-chat/references/catalog.json"
if not CATALOG.is_file():
    CATALOG = ROOT / "references/catalog.json"
MOODS = tuple(dict.fromkeys(row["mood"] for row in json.loads(CATALOG.read_text(encoding="utf-8"))["stickers"]))


def pick_meme(mood=None, query="", exclude=(), rng=None):
    rows = json.loads(CATALOG.read_text(encoding="utf-8"))["stickers"]
    scoped = [row for row in rows if mood is None or row["mood"] == mood]
    if not scoped:
        raise ValueError("No stickers for the selected mood")
    fresh = [row for row in scoped if row["id"] not in exclude]
    pool = fresh or scoped
    tokens = [t for t in re.split(r"[\s,，、;；/|]+", query.lower().strip()) if t]
    if tokens:
        def score(row):
            hay = " ".join([row["label"], row["caption"], row.get("usage", ""), *row["keywords"], row["id"]]).lower()
            return (query.strip().lower() in (row["id"], row["label"].lower()), sum(token in hay for token in tokens))
        best = max(map(score, pool))
        if any(best):
            pool = [row for row in pool if score(row) == best]
    selected = dict((rng or random.SystemRandom()).choice(pool))
    selected["image_path"] = str(ROOT / "assets/stickers" / (selected["id"] + ".png"))
    return selected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mood", choices=MOODS)
    parser.add_argument("--query", default="")
    parser.add_argument("--exclude", action="append", default=[])
    parser.add_argument("--emoji", action="store_true")
    args = parser.parse_args()
    selected = pick_meme(args.mood, args.query, args.exclude)
    print(selected["emoji"] if args.emoji else json.dumps(selected, ensure_ascii=False))


if __name__ == "__main__":
    main()
