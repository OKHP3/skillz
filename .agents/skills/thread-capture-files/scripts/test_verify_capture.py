import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from verify_capture import main, verify


class VerifyCaptureTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        (self.root / "conversation.md").write_text("made-up thread\n")
        (self.root / "user-uploads").mkdir()
        (self.root / "user-uploads" / "notes.txt").write_bytes(b"example")
        self.entry = {
            "path": "user-uploads/notes.txt",
            "sha256": hashlib.sha256(b"example").hexdigest(),
        }

    def tearDown(self):
        self.tmp.cleanup()

    def manifest(self, files, complete=False):
        data = {"complete": complete, "files": files}
        (self.root / "manifest.json").write_text(json.dumps(data))

    def test_complete_capture_passes(self):
        self.manifest([self.entry], complete=True)
        self.assertEqual(verify(self.root), [])

    def test_missing_entry_fails_a_complete_claim(self):
        self.manifest([self.entry, {"name": "a.svg", "status": "missing"}], True)
        self.assertEqual(len(verify(self.root)), 2)

    def test_changed_file_and_unlisted_file(self):
        (self.root / "user-uploads" / "extra.bin").write_bytes(b"x")
        self.manifest([dict(self.entry, sha256="0" * 64)])
        self.assertEqual(
            verify(self.root),
            ["hash mismatch: user-uploads/notes.txt",
             "not in manifest: user-uploads/extra.bin"],
        )

    def test_path_escape_is_rejected(self):
        self.manifest([self.entry, {"path": "../x", "sha256": ""}])
        self.assertIn("outside the file folders: ../x", verify(self.root))

    def test_empty_list_and_empty_text_fail(self):
        (self.root / "conversation.md").write_text("")
        (self.root / "user-uploads" / "notes.txt").unlink()
        self.manifest([], complete=True)
        self.assertIn("no conversation.md text", verify(self.root))
        self.assertIn("no files listed", verify(self.root))

    def test_symlinked_folder_and_stray_folder_are_reported(self):
        with tempfile.TemporaryDirectory() as other:
            (self.root / "user-uploads" / "linked").symlink_to(other)
            (self.root / "uploads").mkdir()
            (self.root / "uploads" / "a.txt").write_text("x")
            self.manifest([self.entry])
            self.assertEqual(
                verify(self.root),
                ["not in manifest: uploads/a.txt",
                 "symlink, not a captured copy: user-uploads/linked"],
            )

    def test_entry_must_sit_in_a_file_folder(self):
        self.manifest([self.entry, {"path": "conversation.md", "sha256": ""}])
        self.assertIn("outside the file folders: conversation.md", verify(self.root))

    def test_status_case_and_unknown_status(self):
        self.manifest([self.entry, {"name": "b", "status": "Missing"}])
        self.assertEqual(verify(self.root), ["missing: b"])
        self.manifest([dict(self.entry, status="ok")])
        with self.assertRaises(ValueError):
            verify(self.root)

    def test_uppercase_hash_and_os_junk_pass(self):
        (self.root / "user-uploads" / ".DS_Store").write_bytes(b"x")
        self.manifest([dict(self.entry, sha256=self.entry["sha256"].upper())], True)
        self.assertEqual(verify(self.root), [])

    def test_malformed_manifest_exits_2(self):
        (self.root / "manifest.json").write_text("[]")
        self.assertEqual(main(["verify", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
