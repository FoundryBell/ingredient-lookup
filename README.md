# ingredient-lookup

An open source food ingredient lookup. Scan a barcode or type a UPC and get the
product's full ingredient list in plain form, plus what is actually known about
each ingredient: documented benefits, potential harms, and who they matter for.

Most scanner apps reduce a product to one opaque score. This project takes the
opposite approach. Show the ingredients. Show the evidence, ingredient by
ingredient, with sources. State uncertainty plainly. Let people judge for their
own situation: allergies, pregnancy, kids, a condition they manage, or just
wanting to know what a chemical name on a label actually is.

## Status

Early, working, in active development.

- The database underneath is built and cleaned: **530,805 US packaged
  products**, every row with a UPC, product name and ingredient list, built
  only from public sources (see [Data](#data)).
- A correction sweep is in progress across the whole file. Every edit has to
  pass the evidence gate in [docs/EDIT-GATE.md](docs/EDIT-GATE.md) before it
  is applied.
- The lookup CLI works against the full database and against the sample in
  this repo.
- The full database is published as a versioned download: see
  [release v1.0.0](https://github.com/FoundryBell/ingredient-lookup/releases/tag/v1.0.0)
  (530,805 products, gzipped CSV, checksum in the release notes).
- The web demo in [web/](web/) runs against the sample data.
- Per-ingredient evidence summaries (benefits, harms, who should care) are
  the current build focus. See [ROADMAP.md](ROADMAP.md).

## Quick start

```bash
git clone https://github.com/FoundryBell/ingredient-lookup.git
cd ingredient-lookup

# look up by UPC
python3 lookup.py 0027000380642

# search by name
python3 lookup.py --name "crushed tomatoes"

# find every product containing an ingredient
python3 lookup.py --ingredient "citric acid"

# run the tests
python3 -m unittest discover -s tests
```

By default the CLI reads `data/sample_products.csv` (250 real products drawn
from the full database). Point it at the full file with `--db`:

```bash
python3 lookup.py --db merged_upc_name_ingredients_final.csv.gz 0850015419904
```

## Web demo

```bash
python3 -m http.server 8000
# open http://localhost:8000/web/
```

The demo loads the sample data, searches by name or UPC, and splits each
ingredient list into individual ingredients.

## Data

Built only from two public sources, merged locally:

| Source | Licence | Role |
|---|---|---|
| [USDA FoodData Central](https://fdc.nal.usda.gov) (Branded Foods) | Public domain / CC0 | Manufacturer-submitted branded data via GS1 |
| [Open Food Facts](https://world.openfoodfacts.org) | ODbL 1.0 | Crowdsourced product data |

Where a UPC exists in both, the USDA record wins: its branded data comes from
manufacturers, so it is the more reliable ingredient statement.

Cleaning rules, in brief: a UPC is never altered or invented. Rows whose code
fails GTIN check-digit validation are quarantined, not fixed by guessing.
Rows whose field holds no real ingredient list are quarantined with a reason.
Every later edit needs evidence from the source itself before it is applied.

The merged database as a whole is distributed under ODbL 1.0, with
attribution to USDA FoodData Central and Open Food Facts. Full detail in
[docs/DATA-SOURCES.md](docs/DATA-SOURCES.md) and the naming schema in
[docs/SCHEMA.md](docs/SCHEMA.md).

## Layout

```
lookup.py          CLI: lookup by UPC, search by name or ingredient
src/
  build_merge.py   rebuilds the merged database from the two sources
  edit_gate.py     evidence gate every database edit must pass
  allergens.py     FDA allergen flagging, stated vs may-contain kept separate
data/
  sample_products.csv   250-product sample of the full database
docs/
  DATA-SOURCES.md  sources, merge rules, licences
  SCHEMA.md        product naming schema (GS1 GDSN)
  EDIT-GATE.md     the rules an edit must satisfy
web/               static demo (sample data)
tests/             unit tests
```

## Licence

Code: MIT. Data: ODbL 1.0 (see [LICENSE.md](LICENSE.md)).

## Maintainer

Ben Coors, Foundry Bell. Issues and corrections welcome. A correction to a
product record needs a source: a label photo, a manufacturer page, or the
same product's record in USDA or Open Food Facts.
