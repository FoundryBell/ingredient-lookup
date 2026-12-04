# Data sources and merge rules

The database is built only from two public sources, downloaded and merged
locally. It is not a scrape of any API.

## Sources

1. **USDA FoodData Central, Branded Foods, CSV** (release dated 2026-10-29)
   https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_branded_food_csv_2026-10-29.zip
   Tables used: `branded_food.csv` joined to `food.csv` on `fdc_id`.
   USDA branded data is submitted by manufacturers through GS1 / 1WorldSync.
2. **Open Food Facts, full product export, CSV.gz** (nightly export)
   https://static.openfoodfacts.org/data/en.openfoodfacts.org.products.csv.gz
   Fields used: `code`, `product_name`, `brands`, `countries_en`,
   `ingredients_text`.

## Merge rules

- **Scope:** US-market products only, and only products with an
  ingredient list.
- **UPC normalisation:** digits only, leading zeros stripped, zero-padded
  to 13 digits (GTIN-13 canonical form), so USDA's 12-digit UPC-A codes
  match Open Food Facts' EAN-style codes for the same product.
- **USDA wins conflicts.** Where a UPC exists in both sources, the USDA
  row is kept and marked `USDA+OFF`. Manufacturer-submitted data is the
  more reliable ingredient statement; Open Food Facts is crowdsourced.
- **Dedupe:** USDA's file carries a new record for every label update
  (about 2.0M records). Only the latest `fdc_id` per UPC is kept.

## Counts at each stage (2026-11-30 build)

- USDA: 442,122 distinct current US UPCs, 439,760 with ingredients kept
- Open Food Facts: 464,006 distinct US UPCs with ingredients
- Present in both: 319,157
- **Merged total: 584,609 rows, 0 duplicate UPCs**

After the wrong-code quarantine (codes failing GTIN validation are moved
out, never corrected by guessing) and the broken-field quarantine, the
current file is **530,805 rows**. See CHANGELOG.md.

## Licences

- USDA FoodData Central data: public domain / CC0.
- Open Food Facts data: Open Database License (ODbL) 1.0, attribution
  required, derived databases shared under ODbL.
- The merged file as a whole is therefore distributed under ODbL 1.0.

## Rebuild

`src/build_merge.py` re-runs the whole pipeline from the files in
`data/src/`: streaming filters, per-UPC dedupe, and the merge.
