"""Allergen flagging for product records.

Flags the FDA major food allergens (FALCPA / FASTER Act list) in a
product's ingredient list, allergen statement and may-contain statement.

Matching is conservative and literal: it reports what the label states,
in the label's own words, and never infers an allergen from an ingredient
that merely might contain it. A sesame seed is sesame. A "natural flavor"
is not flagged as anything, because the label does not say what it is.
"""
import re

# FDA major food allergens, with the label words that state them.
ALLERGENS = {
    "milk": ["milk", "whey", "casein", "lactose", "butter", "cream",
             "cheese", "yogurt", "ghee"],
    "egg": ["egg", "eggs", "albumin", "mayonnaise"],
    "fish": ["fish", "anchovy", "anchovies", "salmon", "tuna", "cod",
             "tilapia", "bass", "trout"],
    "shellfish": ["shrimp", "crab", "lobster", "clam", "oyster",
                  "scallop", "mussel", "shellfish"],
    "tree nuts": ["almond", "walnut", "cashew", "pecan", "pistachio",
                  "hazelnut", "macadamia", "brazil nut", "pine nut",
                  "chestnut", "coconut"],
    "peanut": ["peanut", "peanuts"],
    "wheat": ["wheat", "semolina", "durum", "farina", "spelt"],
    "soy": ["soy", "soya", "soybean", "tofu", "edamame"],
    "sesame": ["sesame", "tahini"],
}


def _contains_word(text, word):
    return re.search(r"\b" + re.escape(word) + r"\b", text) is not None


def flag_allergens(row):
    """Return {allergen: [matched label words]} for one product row.

    Checks ingredients, the allergen statement and may-contain together;
    the caller can tell stated allergens from may-contain by checking
    which field a match came from with flag_by_field().
    """
    text = " ".join([
        row.get("ingredients") or "",
        row.get("allergens") or "",
        row.get("may_contain") or "",
    ]).lower()
    found = {}
    for allergen, words in ALLERGENS.items():
        hits = [w for w in words if _contains_word(text, w)]
        if hits:
            found[allergen] = hits
    return found


def flag_by_field(row):
    """Return {'stated': {...}, 'may_contain': {...}} for one product row.

    'stated' covers the ingredient list and the allergen statement;
    'may_contain' covers only the may-contain field. The distinction is
    the whole point of the label, so it is never merged away.
    """
    stated_row = {
        "ingredients": row.get("ingredients") or "",
        "allergens": row.get("allergens") or "",
        "may_contain": "",
    }
    may_row = {
        "ingredients": "",
        "allergens": "",
        "may_contain": row.get("may_contain") or "",
    }
    return {
        "stated": flag_allergens(stated_row),
        "may_contain": flag_allergens(may_row),
    }
