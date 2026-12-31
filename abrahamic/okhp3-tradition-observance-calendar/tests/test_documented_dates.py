"""Check the dates shown in this package.

Expected dates were computed with pyluach (Hebrew calendar) and hijridate
(Umm al-Qura calendar). They are daytime civil dates.
"""
import json
import re
import unittest
from pathlib import Path

PACKAGE = Path(__file__).parents[1]
SKILL = (PACKAGE / "SKILL.md").read_text(encoding="utf-8")
API = (PACKAGE / "references" / "api-reference.md").read_text(encoding="utf-8")
ICS = (PACKAGE / "references" / "ics-spec.md").read_text(encoding="utf-8")


def json_samples(text):
    return [json.loads(block) for block in re.findall(r"```json\n(.*?)```", text, re.S)]


class DocumentedDateTests(unittest.TestCase):
    def test_validation_table_lists_the_high_holy_days_of_2026(self):
        self.assertRegex(SKILL, r"\| Rosh Hashanah \| 2026 \| September 12.13 \|")
        self.assertIn("| Yom Kippur | 2026 | September 21 |", SKILL)

    def test_hebcal_samples_date_1_tishrei_5787(self):
        for text in (SKILL, API):
            items = [i for s in json_samples(text) for i in s.get("items", [s]) if "hdate" in i]
            self.assertEqual([(i["hdate"], i["date"]) for i in items], [("1 Tishrei 5787", "2026-09-12")])

    def test_aladhan_samples_date_the_start_of_ramadan_1447(self):
        for text in (SKILL, API):
            day, = [s for s in json_samples(text) if "hijri" in s]
            self.assertEqual(day["hijri"]["date"], "01-09-1447")
            civil = day["gregorian"]
            self.assertEqual((civil["date"], civil["day"], civil["month"]["en"]), ("18-02-2026", "18", "February"))

    def test_icalendar_sample_spans_both_days_with_an_exclusive_end(self):
        self.assertIn("DTSTART;VALUE=DATE:20260912\nDTEND;VALUE=DATE:20260914\n", ICS)


if __name__ == "__main__":
    unittest.main()
