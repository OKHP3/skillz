"""Cardinality of the diagrams that okhp3-database-cartographer writes.

Run with: python3 -m unittest scripts.test_schema_to_mermaid
"""

import pathlib
import sys
import unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / "universal/okhp3-database-cartographer/scripts"))

from schema_to_mermaid import infer_cardinality, to_mermaid_erdiagram


class InferCardinality(unittest.TestCase):
    def test_nullable_key_makes_the_parent_optional(self):
        self.assertEqual(infer_cardinality(fk_nullable=False, fk_unique=False), "||--o{")
        self.assertEqual(infer_cardinality(fk_nullable=True, fk_unique=False), "|o--o{")

    def test_unique_key_allows_at_most_one_child(self):
        self.assertEqual(infer_cardinality(fk_nullable=False, fk_unique=True), "||--o|")
        self.assertEqual(infer_cardinality(fk_nullable=True, fk_unique=True), "|o--o|")

    def test_identifying_picks_the_line(self):
        self.assertEqual(infer_cardinality(False, False, identifying=True), "||--o{")
        self.assertEqual(infer_cardinality(False, False, identifying=False), "||..o{")


class Diagram(unittest.TestCase):
    def test_inferred_and_given_cardinality(self):
        text = to_mermaid_erdiagram({
            "entities": [{"name": "ITEM", "columns": [{"name": "parent_id", "type": "int", "constraints": ["FK"]}]}],
            "relationships": [
                {"from": "ITEM", "to": "ITEM", "label": "contains", "fk_nullable": True, "fk_unique": False},
                {"from": "ORDER", "to": "LINE", "label": "holds", "cardinality": "||--|{", "fk_nullable": True, "fk_unique": True},
            ],
        })
        self.assertIn('ITEM |o--o{ ITEM : "contains"', text)
        self.assertIn('ORDER ||--|{ LINE : "holds"', text)

    def test_types_and_names_that_mermaid_cannot_read(self):
        text = to_mermaid_erdiagram({
            "entities": [{"name": "Order Details", "columns": [
                {"name": "Unit Price", "type": "NUMERIC(10, 2)", "constraints": [], "note": "before tax"},
                {"name": "2nd_line", "type": "DOUBLE PRECISION"},
                {"name": "id", "type": "int", "constraints": ["PK"]},
            ]}],
            "relationships": [{"from": "ORDERS", "to": "Order Details", "label": "holds",
                               "fk_nullable": False, "fk_unique": False, "identifying": False}],
        })
        self.assertIn('    "Order Details" {', text)
        self.assertIn('NUMERIC(10_2) Unit_Price "NUMERIC(10, 2); Unit Price; before tax"', text)
        self.assertIn('DOUBLE_PRECISION _2nd_line "DOUBLE PRECISION; 2nd_line"', text)
        self.assertIn("        int id PK\n", text)
        self.assertIn('ORDERS ||..o{ "Order Details" : "holds"', text)

    def test_words_that_mermaid_keeps_for_itself(self):
        text = to_mermaid_erdiagram({
            "entities": [{"name": "class", "columns": [
                {"name": "pk", "type": "int", "constraints": ["PK"]},
                {"name": "_id", "type": "int", "constraints": ["uk", "NOT NULL"]},
                {"name": "area_m\u00b2", "type": "real", "constraints": None, "note": None},
            ]}],
            "relationships": [{"from": "class", "to": "classroom", "label": None, "cardinality": "||--o{"},
                              {"from": "100%", "to": "a\\b", "label": "", "cardinality": "||--o{"}],
        })
        self.assertIn('    "class" {', text)
        self.assertIn('        int _pk PK "pk"\n', text)
        self.assertIn('        int _id UK "NOT NULL"\n', text)
        self.assertIn('        real area_m2 "area_m\u00b2"\n', text)
        self.assertIn('    "class" ||--o{ classroom : ""\n', text)
        self.assertIn('    "100_" ||--o{ "a_b" : ""\n', text)


if __name__ == "__main__":
    unittest.main()
