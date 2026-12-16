import csv
from pathlib import Path
import tempfile
import unittest

from scripts.prepare_data import FIELDS, overlap_key, read_batches, screen_overlaps


def pair(identifier, source, split, english, bengali):
    return dict(zip(FIELDS, (
        identifier, source, split, "linear equations", english, bengali, "approved", "Original",
    ), strict=True))


class PrepareDataTests(unittest.TestCase):
    def test_detects_formula_template_across_splits(self):
        train = pair("A", "project", "train", "Solve $2x + 5 = 9$.", "$2x + 5 = 9$ সমাধান করো।")
        dev = pair("B", "book", "dev", "$7y + 1 = 22$ is given. Find the unknown.", "$7y + 1 = 22$ দেওয়া আছে। অজানা মান নির্ণয় করো।")
        similar_train = {**dev, "split": "train"}
        self.assertEqual(list(screen_overlaps([train, similar_train])), [])
        [(left, right, reasons)] = list(screen_overlaps([train, dev]))
        self.assertEqual((left["id"], right["id"]), ("A", "B"))
        self.assertIn("same marked formula pattern", reasons[0])

    def test_review_key_depends_on_both_prompts(self):
        left = {"id": "A", "english": "Original question."}
        right = {"id": "B", "english": "Another question."}
        self.assertEqual(overlap_key(left, right), overlap_key(right, left))
        self.assertNotEqual(overlap_key(left, right), overlap_key(left, {**right, "english": "Edited."}))

    def test_rejects_source_in_more_than_one_split(self):
        rows = [
            pair("A", "book", "train", "Solve $x + 2 = 4$.", "$x + 2 = 4$ সমাধান করো।"),
            pair("B", "book", "test", "Solve $y + 5 = 7$.", "$y + 5 = 7$ সমাধান করো।"),
        ]
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "reviewed.csv"
            with path.open("w", encoding="utf-8", newline="") as stream:
                writer = csv.DictWriter(stream, fieldnames=FIELDS)
                writer.writeheader()
                writer.writerows(rows)
            with self.assertRaisesRegex(ValueError, "source book crosses splits"):
                read_batches([path])
