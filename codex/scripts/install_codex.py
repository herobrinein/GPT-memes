#!/usr/bin/env python3
"""Install the self-contained skill and merge its Codex preference safely."""
import argparse
import hashlib
import json
import os
import shutil
import tempfile
from pathlib import Path

START = "<!-- chat-memes:start -->"
END = "<!-- chat-memes:end -->"
ROOT = Path(__file__).resolve().parents[1]
STATE = ".chat-memes-install.json"


def merge(existing, instructions, remove=False):
    starts, ends = existing.count(START), existing.count(END)
    if starts != ends or starts > 1:
        raise ValueError("Expression block markers are incomplete or duplicated; no file was changed")
    if starts:
        lo, hi = existing.index(START), existing.index(END)
        if hi < lo:
            raise ValueError("Expression block markers are reversed; no file was changed")
        block = existing[lo:hi + len(END)]
        replacement = "" if remove else START + "\n" + instructions.strip() + "\n" + END
        return existing.replace(block, replacement, 1)
    if remove:
        return existing
    separator = "" if not existing else ("\n" if existing.endswith("\n") else "\n\n")
    return existing + separator + START + "\n" + instructions.strip() + "\n" + END + "\n"


def payload():
    files = {"SKILL.md": ROOT / "skills/expressive-chat/SKILL.md",
             "scripts/pick_meme.py": ROOT / "scripts/pick_meme.py",
             "scripts/prepare_codex_sticker.py": ROOT / "scripts/prepare_codex_sticker.py"}
    for directory, prefix in [
        (ROOT / "skills/expressive-chat/references", "references"),
        (ROOT / "assets/stickers", "assets/stickers"),
    ]:
        for path in directory.rglob("*"):
            if path.is_file():
                files[prefix + "/" + path.relative_to(directory).as_posix()] = path
    return files


def owner_state(skill):
    marker = skill / STATE
    if skill.is_symlink():
        raise ValueError("Skill destination is a symlink; choose a different --skills-dir")
    if skill.exists() and not marker.is_file():
        raise ValueError("Existing expressive-chat skill is not owned by this installer; choose a different --skills-dir")
    if marker.exists():
        state = json.loads(marker.read_text(encoding="utf-8"))
        if state.get("plugin") != "chat-memes":
            raise ValueError("Skill ownership marker does not match chat-memes")
        return state
    return None


def write_atomic(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, temporary = tempfile.mkstemp(prefix=".chat-memes-", dir=path.parent)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            out.write(text)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def run():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codex-dir", type=Path,
                        default=Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex"))
    parser.add_argument("--skills-dir", type=Path, default=Path.home() / ".agents/skills")
    parser.add_argument("--remove", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    override = args.codex_dir / "AGENTS.override.md"
    target = override if override.is_file() and override.read_text(encoding="utf-8").strip() else args.codex_dir / "AGENTS.md"
    existing = target.read_text(encoding="utf-8") if target.exists() else ""
    if not (ROOT / "plugin.json").is_file():
        raise ValueError("Use the extracted GPT-memes-Codex.zip. To build it, see the repository README.")
    instructions = (ROOT / "instructions/codex.md").read_text(encoding="utf-8")
    updated = merge(existing, instructions, args.remove)
    skill = args.skills_dir / "expressive-chat"
    state = owner_state(skill)
    files = payload() if not args.remove else {}
    for source in files.values():
        if not source.is_file():
            raise ValueError("Missing bundled skill file: " + str(source))
    if args.dry_run:
        print(f"Would {'remove' if args.remove else 'install'} chat-memes preference: {target}")
        print(f"Skill directory: {skill}")
        if not args.remove:
            count = sum(name.startswith("assets/stickers/") and name.endswith(".png") for name in files)
            print(f"Bundled skill files: {len(files)}; stickers: {count}")
        return
    if args.remove:
        if state:
            actual = {p.relative_to(skill).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                      for p in skill.rglob("*") if p.is_file() and p.name != STATE}
            if actual == state.get("files"):
                shutil.rmtree(skill)
                print(f"Removed installed skill: {skill}")
            else:
                print(f"Kept edited skill files: {skill}; preference will still be removed")
    else:
        skill.mkdir(parents=True, exist_ok=True)
        hashes = {}
        for relative, source in files.items():
            destination = skill / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.is_symlink():
                raise ValueError("Managed skill file is a symlink: " + str(destination))
            raw = source.read_bytes()
            if not destination.exists() or destination.read_bytes() != raw:
                destination.write_bytes(raw)
                destination.chmod(0o644)
            hashes[relative] = hashlib.sha256(raw).hexdigest()
        version = json.loads((ROOT / "plugin.json").read_text(encoding="utf-8"))["version"]
        write_atomic(skill / STATE, json.dumps({"plugin": "chat-memes", "version": version,
                     "files": hashes}, ensure_ascii=False, indent=2) + "\n")
        print(f"Installed expressive-chat skill ({version}): {skill}")
    if existing != updated:
        write_atomic(target, updated)
    print(f"{'Removed' if args.remove else 'Installed'} expression preference: {target}")
    print("Start a new Codex session. Use $expressive-chat or /skills to confirm discovery.")
    print("PNG is used when the client can output images; otherwise emoji is used.")


if __name__ == "__main__":
    try:
        run()
    except (ValueError, OSError) as error:
        raise SystemExit(str(error))
