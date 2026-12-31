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


if __name__ == "__main__":
    unittest.main()
