"""Exercise the release as a user would, always under temporary profiles."""
import hashlib
import json
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
sys.path.insert(0, str(ROOT / "codex/scripts"))
from sync_gallery import CACHE, LOCK, WORKER, checked_catalog, prefix, read, validate, verify_png
from prepare_codex_sticker import prepare


def run(script, *args):
    return subprocess.run([sys.executable, str(script), *map(str, args)],
                          capture_output=True, text=True, check=True).stdout


class Gallery(unittest.TestCase):
    def test_catalog(self):
        skill, service = checked_catalog()
        self.assertEqual(len(skill), len(service))
        for row in skill:
            self.assertTrue(row["keywords"])
            self.assertIsInstance(row["caption"], str)
        self.assertEqual(len({r["sha256"] for r in service}), len(service))

    def test_bad_inputs(self):
        first = read(WORKER / "catalog.json")[0]
        with self.assertRaises(ValueError):
            validate([first, first])
        with self.assertRaises(ValueError):
            validate([dict(first, id="../x")])
        with self.assertRaises(ValueError):
            prefix(dict(read(LOCK), repository="outside.invalid/a/b"))
        with self.assertRaises(ValueError):
            prefix(dict(read(LOCK), commit="main"))
        raw = (CACHE / (first["id"] + ".png")).read_bytes()
        with self.assertRaises(ValueError):
            verify_png(dict(first, sha256="0" * 64), raw)
        with self.assertRaises(ValueError):
            verify_png(first, raw[:-10])

    def test_readme_art(self):
        url = prefix(read(LOCK))
        paths = re.findall(r'<img src="(https://raw.githubusercontent.com/[^"]+)"', (ROOT / "README.md").read_text(encoding="utf8"))
        self.assertGreaterEqual(len(paths), 3)
        expected = {url + r["id"] + ".png" for r in read(WORKER / "catalog.json")}
        self.assertTrue(set(paths).issubset(expected))


class Release(unittest.TestCase):
    def test_archive_boundaries(self):
        for line in (ROOT / "dist/SHA256SUMS").read_text().splitlines():
            digest, name = line.split()
            path = ROOT / "dist" / name
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), digest)
            with zipfile.ZipFile(path) as z:
                self.assertIsNone(z.testzip())
                for f in z.namelist():
                    self.assertFalse(set(Path(f).parts) & {"..", "node_modules", ".wrangler", ".app.json", ".git", ".env"})
                if name.endswith("Plugin.zip"):
                    meta = json.loads(z.read("chat-memes/plugin.json"))
                    self.assertNotIn("apps", meta["extensions"]["com.openai"])
                    self.assertNotIn("email", meta["author"])
                    self.assertIn("chat-memes/skills/expressive-chat/SKILL.md", z.namelist())
                    server = json.loads(z.read("chat-memes/mcp.json"))["mcpServers"]["chat-memes-images"]
                    self.assertEqual(server["extensions"]["com.openai"]["auth"]["type"], "none")
                if name.endswith("Worker.zip"):
                    self.assertEqual(z.read("chat-memes-images/dist/worker.mjs"), (ROOT / "worker/dist/worker.mjs").read_bytes())

    def test_offline(self):
        with tempfile.TemporaryDirectory(prefix="chat memes ") as td:
            temp = Path(td)
            with zipfile.ZipFile(ROOT / "dist/GPT-memes-Codex.zip") as z:
                z.extractall(temp)
            base = temp / "chat-memes"
            profile, skills = temp / "codex", temp / "skills"
            profile.mkdir()
            instructions = profile / "AGENTS.override.md"
            instructions.write_text("Preserve my existing rules.\n", encoding="utf-8")
            installer = base / "scripts/install_codex.py"
            args = ["--codex-dir", profile, "--skills-dir", skills]
            run(installer, *args, "--dry-run")
            self.assertFalse(skills.exists())
            for _ in range(2):
                run(installer, *args)
            self.assertEqual(instructions.read_text(encoding="utf-8").count("<!-- chat-memes:start -->"), 1)
            folder = skills / "expressive-chat"
            rows = read(folder / "references/catalog.json")["stickers"]
            self.assertEqual(len(rows), len(read(WORKER / "catalog.json")))
            selected = json.loads(run(folder / "scripts/pick_meme.py", "--query", "谢谢你呀"))
            self.assertEqual(selected["id"], "thanks-gift")
            for row in rows:
                key = row["id"]
                a = prepare(key, temp / "output", folder)
                b = prepare(key, temp / "output", folder, folder / row["resource"])
                self.assertEqual(a["sha256"], b["sha256"])
                self.assertIn(a["image_markdown"], a["reply_markdown"])
                self.assertEqual(Path(a["file_path"]).read_bytes(), (CACHE / (key + ".png")).read_bytes())
            with self.assertRaises(ValueError):
                prepare("../file", temp / "output", folder)
            run(installer, *args, "--remove")
            self.assertFalse(folder.exists())
            self.assertEqual(instructions.read_text(encoding="utf-8").strip(), "Preserve my existing rules.")


if __name__ == "__main__":
    unittest.main()
