import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

import allergens


def row(ingredients="", allergens_="", may_contain=""):
    return {"ingredients": ingredients, "allergens": allergens_,
            "may_contain": may_contain}


class TestFlagAllergens(unittest.TestCase):
    def test_peanut_in_ingredients(self):
        found = allergens.flag_allergens(
            row("MILKFAT, PEANUT BUTTER CUPS (PEANUTS, SUGAR)"))
        self.assertIn("peanut", found)
        self.assertIn("milk", found)

    def test_word_boundaries(self):
        # "egg" inside another word must not flag egg.
        found = allergens.flag_allergens(row("EGGPLANT, TOMATO"))
        self.assertNotIn("egg", found)

    def test_natural_flavor_flags_nothing(self):
        found = allergens.flag_allergens(row("WATER, NATURAL FLAVOR"))
        self.assertEqual(found, {})

    def test_stated_vs_may_contain(self):
        flags = allergens.flag_by_field(
            row("ENRICHED FLOUR (WHEAT FLOUR)", may_contain="May contain soy"))
        self.assertIn("wheat", flags["stated"])
        self.assertNotIn("soy", flags["stated"])
        self.assertIn("soy", flags["may_contain"])


if __name__ == "__main__":
    unittest.main()
