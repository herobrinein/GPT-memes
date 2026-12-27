#!/usr/bin/env python3
"""Build deterministic public archives from an explicit allowlist of source files."""
import base64
import hashlib
import subprocess
import zipfile
from pathlib import Path

from sync_gallery import ROOT, CACHE, INDEX, checked_catalog, dump, read

OUTPUT = ROOT / "dist"
PLUGIN = ROOT / "plugin"
WORKER = ROOT / "worker"
CODEX = ROOT / "codex"
SHARED = {"LICENSE": ROOT / "LICENSE",
          "docs/gpt-dragon-character.md": ROOT / "docs/gpt-dragon-character.md"}


def archive(filename, directory, entries):
    path = OUTPUT / filename
    with zipfile.ZipFile(path, "w") as package:
        for name, source in sorted(entries.items()):
            data = source.read_bytes() if isinstance(source, Path) else source
            info = zipfile.ZipInfo(directory + "/" + name)
            info.create_system = 3
            info.external_attr = 0o100644 << 16
            package.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=6)
    with zipfile.ZipFile(path) as check:
        if check.testzip() is not None:
            raise ValueError("Bad ZIP: " + filename)
    print(filename, path.stat().st_size, "bytes")
    return hashlib.sha256(path.read_bytes()).hexdigest() + "  " + filename + "\n"


def local_resources(metadata, catalog, service):
    meta = {key: metadata[key] for key in ("$schema", "name", "version", "author", "license")}
    meta["description"] = "GPT娘随聊表情 · Codex 离线版"
    files = {**SHARED, "plugin.json": dump(meta).encode(),
             "README.md": CODEX / "README.md", "instructions/codex.md": CODEX / "instructions.md",
             "skills/expressive-chat/SKILL.md": CODEX / "SKILL.md"}
    for name in ("install_codex.py", "pick_meme.py", "prepare_codex_sticker.py"):
        files["scripts/" + name] = CODEX / "scripts" / name
    refs = "skills/expressive-chat/references/"
    rows = []
    for info, item in zip(catalog, service):
        key = info["id"]
        png = CACHE / (key + ".png")
        row = dict(info, width=item["width"], height=item["height"], sha256=item["sha256"],
                   resource=f"references/stickers/{key}.json")
        rows.append(row)
        files["assets/stickers/" + png.name] = png
        resource = dict(row, mime_type="image/png", png_base64=base64.b64encode(png.read_bytes()).decode("ascii"))
        files[refs + "stickers/" + key + ".json"] = dump(resource).encode()
    files[refs + "catalog.json"] = dump({"pack": {"count": len(rows)}, "stickers": rows}).encode()
    return files


def main():
    catalog, service = checked_catalog()
    meta = read(PLUGIN / "plugin.json")
    if read(WORKER / "package.json")["version"] != meta["version"]:
        raise ValueError("Release versions differ between plugin and Worker")
    if "apps" in meta["extensions"]["com.openai"] or "email" in meta["author"]:
        raise ValueError("Remove personal plugin metadata before packaging")
    subprocess.run(["node", "scripts/build.mjs"], check=True, cwd=WORKER)
    OUTPUT.mkdir(exist_ok=True)
    portable = {name: PLUGIN / name for name in (
        "plugin.json", "mcp.json", "README.md", "instructions/chatgpt.txt",
        "skills/expressive-chat/SKILL.md", INDEX.relative_to(PLUGIN).as_posix())}
    worker = {name: WORKER / name for name in (
        "README.md", "dist/worker.mjs", "wrangler.jsonc", "package-lock.json", "package.json",
        "src/core.mjs", "src/github-source.mjs", "src/mcp-worker.mjs", "src/native-results.mjs",
        "src/widget.mjs", "src/widget-template.html", "src/catalog.json", "src/worker.mjs",
        "scripts/build.mjs", "scripts/verify-live.mjs", "scripts/verify-workers-runtime.mjs",
        "scripts/export-png.mjs")}
    sums = archive("GPT-memes-Plugin.zip", "chat-memes", {**SHARED, **portable})
    sums += archive("GPT-memes-Codex.zip", "chat-memes", local_resources(meta, catalog, service))
    sums += archive("GPT-memes-Worker.zip", "chat-memes-images", {**SHARED, **worker})
    (OUTPUT / "SHA256SUMS").write_bytes(sums.encode())


if __name__ == "__main__":
    main()
