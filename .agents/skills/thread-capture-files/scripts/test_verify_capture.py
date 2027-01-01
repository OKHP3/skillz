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
        self.assertIn("outside the capture folder: ../x", verify(self.root))

    def test_malformed_manifest_exits_2(self):
        (self.root / "manifest.json").write_text("[]")
        self.assertEqual(main(["verify", str(self.root)]), 2)


if __name__ == "__main__":
    unittest.main()
