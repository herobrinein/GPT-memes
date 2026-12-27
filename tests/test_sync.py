"""Exercise adding an ID in temporary checkouts without publishing or changing the real pin."""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from index_gallery import index
from sync_gallery import CACHE, read, dump


class Sync(unittest.TestCase):
    def test_add_id(self):
        with tempfile.TemporaryDirectory() as temp:
            src = Path(temp) / "code"
            gallery = Path(temp) / "gallery"
            for rel in ["gallery.lock.json", "README.md", "plugin/skills/expressive-chat/references/catalog.json",
                        "scripts/sync_gallery.py", "worker/src/catalog.json", "worker/src/github-source.mjs"]:
                (src / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(ROOT / rel, src / rel)
            shutil.copytree(CACHE, gallery / "stickers")
            skill = src / "plugin/skills/expressive-chat/references/catalog.json"
            old = read(skill)["stickers"]
            rows = [dict(id=r["id"], label=r["label"], mood=r["mood"], emoji=r["emoji"], usage=r["usage"]) for r in old]
            rows.append(dict(rows[0], id="test-only", label="测试样例"))
            shutil.copyfile(CACHE / "happy-heart.png", gallery / "stickers/test-only.png")
            (gallery / "catalog.json").write_text(dump({"stickers": rows}), encoding="utf-8")
            index(gallery, "9.9.9")
            import importlib.util
            spec = importlib.util.spec_from_file_location("isolated", src / "scripts/sync_gallery.py")
            isolated = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(isolated)
            lock = dict(read(isolated.LOCK), commit="a" * 40)
            with self.assertRaises(ValueError):
                isolated.synchronize(gallery, lock, False)
            self.assertEqual(read(skill)["stickers"], old)
            isolated.synchronize(gallery, lock, True)
            isolated.synchronize(gallery, lock, False)
            new, service = isolated.checked_catalog()
            self.assertEqual(new[:-1], old)
            self.assertEqual(service[-1]["id"], "test-only")
            self.assertEqual(new[-1]["keywords"], ["测试样例"])
            self.assertIn("/" + lock["commit"] + "/stickers/test-only.png", service[-1]["imageUrl"])
