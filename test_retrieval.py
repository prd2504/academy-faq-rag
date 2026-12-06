"""Retrieval regression test: runs in CI with no API key.
python -m unittest -v"""
import json
import unittest

from bm25 import tokenize
from retrieve import centres_in, retrieve


class RetrievalTest(unittest.TestCase):
    def test_golden_set_top1(self):
        golden = json.load(open("golden.json"))
        for item in golden:
            if not item["answerable"]:
                continue
            with self.subTest(q=item["question"]):
                self.assertEqual(retrieve(item["question"])[0][0], item["expected_doc"])

    def test_stopwords_removed(self):
        self.assertEqual(tokenize("What time does the Bhandup batch end?"), ["time", "bhandup", "batch", "end"])

    def test_centre_aliases(self):
        self.assertEqual(centres_in("Any batch at RBI Colony?"), {"doc_rbi"})
        self.assertEqual(centres_in("Dadar or Ruia?"), {"doc_dadar", "doc_ruia"})
        self.assertEqual(centres_in("Is there a batch on Sunday?"), set())

    def test_no_overlap_returns_nothing(self):
        self.assertEqual(retrieve("quantum chromodynamics"), [])


if __name__ == "__main__":
    unittest.main()
