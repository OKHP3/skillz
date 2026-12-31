import subprocess
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).parents[1]
SCRIPT = PACKAGE / "scripts" / "check-gis-setup.cjs"


def check(source, *args, name="auth.ts", timeout=None):
    with tempfile.TemporaryDirectory() as folder:
        root = Path(folder)
        (root / "src").mkdir()
        (root / "index.html").write_text(
            '<script src="https://accounts.google.com/gsi/client" async defer></script>', encoding="utf-8")
        (root / "src" / name).write_text(
            "const id = GOOGLE_CLIENT_ID; initTokenClient(); const expiry = 'gal_expiry';\n" + source + "\n",
            encoding="utf-8")
        return subprocess.run(["node", str(SCRIPT), "--root", str(root), *args],
                              capture_output=True, text=True, encoding="utf-8", timeout=timeout)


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

    def test_rejects_indirect_token_writes_beside_session_storage(self):
        for source in (
            "localStorage?.setItem('gal_token', t);",
            "window.localStorage!.setItem?.('gal_token', t);",
            "localStorage['setItem']('gal_token', t);",
            "localStorage.setItem('auth', JSON.stringify({ access_token: r.access_token }));",
            "localStorage.setItem('google', tokenResponse.access_token);",
            "localStorage.setItem(makeKey('a', 'b'), accessToken);",
            "const KEYS = { auth: 'gal_token' }; localStorage.setItem(KEYS.auth, t);",
            "const t = resp.access_token; localStorage.setItem(KEYS.auth, t);",
            "function done({ access_token: t }) { localStorage.setItem(KEYS.auth, t); }",
            "const saved = sessionStorage.getItem('gal_token'); localStorage.setItem('auth', saved);",
            "const { localStorage: store } = window; store.setItem('gal_token', t);",
            "const store = window.localStorage; store.setItem('gal_token', t);",
            "const { setItem: save } = localStorage; save('gal_token', t);",
            "const { setItem } = localStorage; setItem('gal_token', t);",
            "localStorage.auth = resp.access_token;",
            "const TOKEN_KEY = 'auth'; localStorage.setItem(TOKEN_KEY, t);",
            "localStorage.setItem('auth', clientAccessToken);",
            "localStorage.setItem('auth', resp!.access_token);",
            "localStorage.setItem('auth', t2 !== null ? accessToken : '');",
            "localStorage.setItem('auth', JSON.stringify({ blob: '" + "x" * 6000 + "', accessToken }));",
        ):
            with self.subTest(source[:80]):
                result = check("sessionStorage.setItem('gal_token', x);\n" + source)
                self.assertEqual(result.returncode, 1, result.stdout)
                self.assertIn("Token may be stored in localStorage", result.stdout)

    def test_accepts_local_storage_that_holds_no_sign_in_token(self):
        for source in (
            "localStorage.setItem('design-tokens', JSON.stringify(designTokens));",
            "localStorage.setItem('csrf_token_seen', '1');",
            "localStorage.setItem('has_token', String(!!token));",
            "localStorage.setItem('signed-in', token ? '1' : '0');",
            "localStorage.setItem('signed-in', String(token !== null));",
            "localStorage.setItem('signed-in', String(undefined !== accessToken));",
            "localStorage.setItem('usage', String(promptTokens));",
            "localStorage.setItem('tokenCount', String(tokens.length));",
            "localStorage.setItem('gal_token_expiry', String(expiresAt));",
            "const KEY = 'theme'; localStorage.setItem(KEY, 'dark'); useToken(token);",
            "const prefs = loadPrefs(token); localStorage.setItem('prefs', JSON.stringify(prefs));",
            "// localStorage.setItem('gal_token', t);",
            "/* Never call localStorage.setItem('gal_token', t). */ localStorage.getItem('theme');",
        ):
            with self.subTest(source):
                self.assertEqual(check(source).returncode, 0)
                result = check("sessionStorage.setItem('gal_token', x);\n" + source)
                self.assertEqual(result.returncode, 0, result.stdout)
                self.assertIn("gal_token found with sessionStorage", result.stdout)

    def test_scans_every_javascript_module_extension(self):
        for name in ("auth.jsx", "auth.mjs", "auth.cjs", "auth.tsx", "auth.js"):
            with self.subTest(name):
                self.assertEqual(check("sessionStorage.setItem('gal_token', t);", name=name).returncode, 0)
                self.assertEqual(check("localStorage.setItem('gal_token', t);", name=name).returncode, 1)

    def test_long_and_minified_input_stays_fast(self):
        size = 200_000
        for unit in ("0a", "a.", "a:1,", "a-", " ", "\\`", "/*", "'\"", "localStorage[",
                     "localStorage.setItem(", "{localStorage:a ", "a?", "x='y',"):
            text = unit * (size // len(unit))
            for source in ("const blob = '" + text + "';", text, "localStorage.setItem('k', " + text):
                with self.subTest(unit=unit, start=source[:12]):
                    check(source, timeout=5)

    def test_reading_the_token_from_local_storage_fails_without_session_storage(self):
        self.assertEqual(check("const saved = localStorage.getItem('gal_token');").returncode, 1)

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
