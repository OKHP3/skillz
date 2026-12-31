import subprocess
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).parents[1]
SCRIPT = PACKAGE / "scripts" / "check-gis-setup.cjs"


def check(source, *args):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "src").mkdir()
        (root / "index.html").write_text(
            '<script src="https://accounts.google.com/gsi/client" async defer></script>', encoding="utf-8")
        (root / "src" / "auth.ts").write_text(
            "const id = GOOGLE_CLIENT_ID; initTokenClient(); const expiry = 'gal_expiry';\n" + source + "\n",
            encoding="utf-8")
        return subprocess.run(["node", str(SCRIPT), "--root", str(root), *args],
                              capture_output=True, text=True, encoding="utf-8")


class TokenStorageTests(unittest.TestCase):
    def test_rejects_a_token_in_local_storage(self):
        for source in (
            "localStorage.setItem('gal_token', t);",
            "localStorage.setItem(TOKEN_KEY, t); sessionStorage.setItem('gal_expiry', e); // gal_token",
            "localStorage['gal_token'] = t;",
            "const KEY = 'gal_token'; localStorage.setItem(KEY, t);",
        ):
            with self.subTest(source):
                result = check(source)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("Token may be stored in localStorage", result.stdout)

    def test_does_not_call_unrelated_session_storage_token_storage(self):
        result = check("sessionStorage.setItem('tab', '1');")
        self.assertNotIn("found with sessionStorage", result.stdout)
        self.assertIn("Could not verify token key", result.stdout)

    def test_accepts_session_storage_beside_unrelated_local_storage(self):
        result = check("sessionStorage.setItem('gal_token', t); localStorage.setItem('theme', 'dark'); "
                       "localStorage.removeItem('gal_token');")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("gal_token found with sessionStorage", result.stdout)

    def test_accepts_the_bundled_hook_and_a_custom_token_key(self):
        hook = (PACKAGE / "references" / "useGoogleAuth.ts").read_text(encoding="utf-8")
        self.assertEqual(check(hook).returncode, 0)
        key = ("--token-key", "my.key")
        self.assertEqual(check("sessionStorage.setItem('my.key', t);", *key).returncode, 0)
        self.assertEqual(check("localStorage.setItem('my.key', t);", *key).returncode, 1)


if __name__ == "__main__":
    unittest.main()
