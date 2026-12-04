# Data

`sample_products.csv` holds 250 real products drawn at random from the full
merged database, sorted by product name. Columns:

| Column | Meaning |
|---|---|
| `upc` | GTIN-13, exactly as normalised by the merge (never altered after) |
| `brand` | Brand as on packaging |
| `product_name` | Product name as the source states it |
| `ingredients` | The ingredient list, verbatim from the winning source |
| `source` | `USDA`, `OFF`, or `USDA+OFF` (in both; USDA record kept) |
| `allergens` | Source-stated allergens (blank = not stated) |
| `may_contain` | Source-stated may-contain (blank = not stated) |
| `facility` | Source-stated facility information (blank = not stated) |
| `other_information` | Other source-stated label information |

The full database (530,805 rows) is distributed as a release asset, not a
repo file. To rebuild it yourself from the two public sources, see
[../docs/DATA-SOURCES.md](../docs/DATA-SOURCES.md) and `src/build_merge.py`.
