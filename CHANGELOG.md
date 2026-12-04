# Changelog

## Unreleased

- Correction sweep, single pass over the full database: one candidate at a
  time, every edit through the gate, cold re-read of every edited row.
- Allergen, may-contain and facility enrichment from source-stated fields.
- Per-ingredient evidence summaries in draft (benefits, harms, who it
  matters for, sources cited).

## 2026-12-02

- Personal read of the full database completed, end to end: 530,805 rows.
- Rows whose field held no real ingredient list quarantined with reasons
  (3,014 rows in `quarantined_broken_fields.csv.gz`, preserved, not deleted).
- Full audit of every post-build edit. 61 corrections, including restoring
  source-stated may-contain statements that an earlier URL cleanup had cut.
- `src/edit_gate.py` added: from here on, no edit is applied unless it
  passes one of the gate's evidence rules.

## 2026-11-30

- First build of the merged database: 584,609 products with UPC, product
  name and ingredient list, from USDA FoodData Central (2026-10-29 release)
  and the Open Food Facts full export. USDA wins conflicts.
- Cleaning pass: `INGREDIENTS:` field labels stripped, HTML entities
  decoded, markup removed, whitespace tidied. Lossless rules only.
- 50,797 rows whose codes fail GTIN validation moved to
  `quarantined_wrong_codes.csv.gz`. No code was altered or invented.
- GS1 GDSN naming schema adopted (docs/SCHEMA.md). The word for a
  distinguishing characteristic is the thing it is (flavour, scent, shade),
  never a generic placeholder.
- Lookup CLI first version: by UPC, by name, by ingredient.
