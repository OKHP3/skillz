import json
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

PACKAGE = Path(__file__).parents[1]


def run(root, script, *args):
    return subprocess.run(["node", str(root / "scripts" / script), *args],
                          capture_output=True, text=True, encoding="utf-8")


class ScriptTests(unittest.TestCase):
    def test_check_date_reads_the_corrected_tables(self):
        self.assertRegex(run(PACKAGE, "check-date.cjs", "2026-03-10").stdout, "RETROGRADE . ends 2026-03-20")
        self.assertIn("Next: 2026-06-29", run(PACKAGE, "check-date.cjs", "2026-06-26").stdout)
        self.assertIn("Full Moon", run(PACKAGE, "check-date.cjs", "2026-08-28").stdout)

    def test_records_do_not_contradict_the_june_2026_station(self):
        evals = (PACKAGE / "evals" / "evals.json").read_text(encoding="utf-8")
        self.assertNotIn("late June 2026", evals)
        self.assertIn("June 26, 2026", evals)
        benchmark = json.loads((PACKAGE / "benchmarks" / "benchmark.json").read_text(encoding="utf-8"))
        self.assertIn("retrograde on June 29, 2026", benchmark["corrections"][0]["correction"])

    def test_check_date_rejects_impossible_dates(self):
        self.assertEqual(run(PACKAGE, "check-date.cjs", "2026-02-30").returncode, 1)

    def test_validator_accepts_the_shipped_tables(self):
        self.assertEqual(run(PACKAGE, "validate-mercury-dates.cjs").returncode, 0)

    def test_validator_rejects_drift_and_wrong_stations(self):
        both = ("scripts/check-date.cjs", "references/celestial.ts")
        cases = [
            (both[:1], "2028-09-19", "2028-09-20", "TABLES DIFFER"),
            # The right ascension station, in both files.
            (both, "2030-12-25", "2030-12-27", "WRONG STATION"),
        ]
        for files, old, new, message in cases:
            with self.subTest(message), tempfile.TemporaryDirectory() as folder:
                root = Path(folder)
                for name in ("scripts", "references"):
                    shutil.copytree(PACKAGE / name, root / name)
                for file in files:
                    text = (root / file).read_text(encoding="utf-8")
                    self.assertIn(old, text)
                    (root / file).write_text(text.replace(old, new, 1), encoding="utf-8")
                result = run(root, "validate-mercury-dates.cjs")
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)


if __name__ == "__main__":
    unittest.main()
