import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import lookup


class TestSplitIngredients(unittest.TestCase):
    def test_top_level_commas_only(self):
        text = "TOMATOES, PUREE (TOMATOES, WATER), SALT, CITRIC ACID"
        self.assertEqual(
            lookup.split_ingredients(text),
            ["TOMATOES", "PUREE (TOMATOES, WATER)", "SALT", "CITRIC ACID"],
        )

    def test_trailing_period_kept_with_last(self):
        self.assertEqual(lookup.split_ingredients("WILD SALMON."),
                         ["WILD SALMON."])

    def test_empty(self):
        self.assertEqual(lookup.split_ingredients(""), [])
        self.assertEqual(lookup.split_ingredients(None), [])


class TestSampleDb(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows = lookup.load(lookup.DEFAULT_DB)

    def test_sample_has_250_rows(self):
        self.assertEqual(len(self.rows), 250)

    def test_every_row_has_upc_and_ingredients(self):
        for row in self.rows:
            self.assertTrue(row["upc"].strip())
            self.assertTrue(row["ingredients"].strip())

    def test_upc_lookup_ignores_leading_zeros(self):
        row = lookup.by_upc(self.rows, "27000380642")
        self.assertIsNotNone(row)
        self.assertEqual(row["upc"], "0027000380642")
        self.assertIn("TOMATO", row["product_name"].upper())

    def test_upc_lookup_miss(self):
        self.assertIsNone(lookup.by_upc(self.rows, "0000000000000"))

    def test_ingredient_search(self):
        hits = lookup.by_ingredient(self.rows, "citric acid")
        self.assertTrue(hits)
        for hit in hits:
            self.assertIn("citric acid", hit["ingredients"].lower())


if __name__ == "__main__":
    unittest.main()
