import stat
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

from vulnminer.discovery import _compose_contexts, _has_code, _read, _stack, discover_services
from vulnminer.paths import is_link, safe_path, walk_paths
from vulnminer.policy import load_config
from vulnminer.scanner import collect_files


class PathSafetyTests(unittest.TestCase):
    def link(self, target, path, directory=False):
        try:
            path.symlink_to(target, target_is_directory=directory)
        except OSError as exc:
            self.skipTest(f"No se pueden crear enlaces simbólicos: {exc}")

    def test_reparse_point_detected(self):
        info = SimpleNamespace(st_mode=stat.S_IFDIR, st_file_attributes=0x400)
        with patch.object(Path, "lstat", return_value=info):
            self.assertTrue(is_link(Path("junction")))

    def test_external_path_and_parent_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            self.assertFalse(safe_path(root / ".." / "outside.py", root))
            self.assertFalse(safe_path(Path(tmp) / "outside.py", root))
            self.assertTrue(safe_path(root / "app.py", root))

    def test_file_links_are_not_read_or_discovered(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            root.mkdir()
            target = base / "outside.txt"
            target.write_text('"express"\ndef unsafe():\n    pass\n', encoding="utf-8")
            self.link(target, root / "package.json")
            self.link(target, root / "linked.py")
            self.assertEqual(_read(root / "package.json", root=root), "")
            self.assertEqual(_stack(root), ([], []))
            self.assertFalse(_has_code(root))
            self.assertEqual(discover_services(root), [])
            omissions = []
            self.assertEqual(list(collect_files(root, root, omissions=omissions)), [])
            self.assertEqual({item["motivo"] for item in omissions}, {"enlace_simbolico"})

    def test_directory_links_and_ancestors_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root, outside = base / "project", base / "outside"
            root.mkdir(); outside.mkdir()
            (outside / "app.py").write_text("def f():\n    pass\n")
            self.link(outside, root / "linked", directory=True)
            self.assertFalse(safe_path(root / "linked" / "app.py", root))
            self.assertNotIn(root / "linked" / "app.py", list(walk_paths(root, root)))
            self.assertEqual(discover_services(root), [])

    def test_linked_policy_rejected_even_when_broken(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp) / "project"
            root.mkdir()
            self.link(Path(tmp) / "absent.yml", root / ".vulnminer.yml")
            with self.assertRaises(ValueError):
                load_config(root)

    def test_linked_compose_not_read(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp)
            root = base / "project"
            root.mkdir()
            target = base / "compose.yml"
            target.write_text("services:\n  app:\n    build: ./app\n")
            self.link(target, root / "compose.yml")
            self.assertEqual(_compose_contexts(root), {})

    def test_links_to_internal_files_are_also_excluded(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "app.py"
            source.write_text("def f():\n    pass\n")
            self.link(source, root / "alias.py")
            omissions = []
            files = list(collect_files(root, root, omissions=omissions))
            self.assertEqual([item[1] for item in files], ["app.py"])
            self.assertEqual(omissions, [{"archivo": "alias.py", "motivo": "enlace_simbolico"}])


if __name__ == "__main__":
    unittest.main()
