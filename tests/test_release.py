from __future__ import annotations

import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from zipfile import ZipFile, ZipInfo

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from release import build, collect_files, create_archive, verify_archive


class ReleaseTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="fde-release-")
        self.root = Path(self.temp.name)
        self.files = {"SKILL.md": b'---\nname: fde\ndescription: Method\nmetadata:\n  version: "3.1.0"\n---\n',
                      "scripts/example.py": b"print(42)\n"}

    def tearDown(self):
        self.temp.cleanup()

    def package(self):
        path = self.root / "original.zip"
        create_archive(path, self.files, {"agent_evaluation": "not_run"})
        return path

    def rewrite(self, path, transform):
        with ZipFile(path) as archive:
            values = {name: archive.read(name) for name in archive.namelist()}
        transform(values)
        output = self.root / "modified.zip"
        with ZipFile(output, "w") as archive:
            for name, content in values.items():
                archive.writestr(name, content)
        return output

    def test_archive_exact_content_and_stable_build(self):
        path = self.package()
        second = self.root / "second.zip"
        create_archive(second, self.files, {"agent_evaluation": "not_run"})
        self.assertEqual(path.read_bytes(), second.read_bytes())
        self.assertEqual(verify_archive(path)["files"], 2)
        with ZipFile(path) as archive:
            self.assertEqual(archive.read("fde/scripts/example.py"), self.files["scripts/example.py"])

    def test_tampered_content_rejected(self):
        path = self.rewrite(self.package(), lambda values: values.update({"fde/scripts/example.py": b"print(43)\n"}))
        with self.assertRaisesRegex(ValueError, "Content mismatch"):
            verify_archive(path)

    def test_missing_or_extra_file_rejected(self):
        path = self.rewrite(self.package(), lambda values: values.pop("fde/scripts/example.py"))
        with self.assertRaisesRegex(ValueError, "File set"):
            verify_archive(path)

    def test_unsafe_path_rejected(self):
        path = self.rewrite(self.package(), lambda values: values.update({"fde/../escape.py": b"unsafe"}))
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            verify_archive(path)

    def test_manifest_identity_tampering_rejected(self):
        def change(values):
            manifest = json.loads(values["fde/RELEASE.json"])
            manifest["build_id"] = "fake"
            values["fde/RELEASE.json"] = json.dumps(manifest).encode()
        path = self.rewrite(self.package(), change)
        with self.assertRaisesRegex(ValueError, "identity"):
            verify_archive(path)

    def test_existing_package_is_not_overwritten(self):
        path = self.package()
        original = path.read_bytes()
        with self.assertRaises(FileExistsError):
            create_archive(path, self.files, {})
        self.assertEqual(path.read_bytes(), original)

    def test_cache_not_distributed(self):
        (self.root / "SKILL.md").write_bytes(self.files["SKILL.md"])
        cache = self.root / "__pycache__"
        cache.mkdir()
        (cache / "a.pyc").write_bytes(b"cache")
        self.assertEqual(set(collect_files(self.root)), {"SKILL.md"})

    def test_duplicate_member_rejected(self):
        path = self.package()
        with ZipFile(path, "a") as archive:
            with self.assertWarns(UserWarning):
                archive.writestr("fde/SKILL.md", self.files["SKILL.md"])
        with self.assertRaisesRegex(ValueError, "Duplicate"):
            verify_archive(path)

    def test_symlink_member_rejected(self):
        path = self.package()
        with ZipFile(path, "a") as archive:
            entry = ZipInfo("fde/shortcut")
            entry.external_attr = 0o120777 << 16
            archive.writestr(entry, "outside")
        with self.assertRaisesRegex(ValueError, "Unsafe"):
            verify_archive(path)

    def test_builder_refuses_unsupported_python_without_output(self):
        output = self.root / "never-created.zip"
        with patch("release.sys.version_info", (3, 9, 6)):
            with self.assertRaisesRegex(ValueError, "Python 3.10"):
                build(output)
        self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
