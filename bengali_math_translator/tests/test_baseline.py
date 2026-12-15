import csv
import unittest

from scripts.baseline import DEMO, translate_with_math


class BaselineTests(unittest.TestCase):
    def test_demo_has_twelve_unique_examples_with_draft_references(self):
        with DEMO.open(encoding="utf-8-sig", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 12)
        self.assertEqual(len({row["id"] for row in rows}), 12)
        self.assertTrue(all(row["english"] and row["draft_reference"] for row in rows))

    def test_protects_explicit_equations_and_whitespace(self):
        source = "Solve $3x = 12$ and check $x = 4$"
        expected = "SOLVE $3x = 12$ AND CHECK $x = 4$"
        self.assertEqual(translate_with_math(source, str.upper), expected)


if __name__ == "__main__":
    unittest.main()
