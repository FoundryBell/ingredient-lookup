# Product naming schema — GS1 GDSN standard (adopted 2026-11-30)

Field names and definitions follow the GS1 GDSN / Global Data Model
attributes, not invented labels. The full product name (tradeItemDescription)
is built ONLY by concatenating these, in this order:

| Field | GS1 attribute | Meaning | SmartLabel source |
|---|---|---|---|
| brand_name | brandName | Brand as on packaging | enumeration `brand` |
| sub_brand | subBrand | Second-level brand, if any | enumeration `subbrand` |
| functional_name | functionalName | What the product is | LI `title`; Scanbuy `product_name`; else enumeration `common` |
| flavor | (the distinguishing characteristic, named for what it is) | The flavour of the product; for personal care, the scent or shade, exactly as the source states it | LI `flavour` |
| net_content | netContent | Amount in the pack | LI `productSize`; Scanbuy `descriptive_size` |
| trade_item_description | tradeItemDescription | brand + sub-brand + functional name + flavor + net content, skipping any part already contained in an earlier part | constructed |

Naming rule (Yogi, 2026-11-30): never the word "variant" — every field is
named for the actual thing it holds.

Also kept: brand_owner (enumeration `company_name`), upc (GTIN-13 or
GTIN-14, exactly as the source serves it),
ingredients (verbatim), allergens_contains / allergens_may_contain
(strictly from the source's stated presence — blank means NOT STATED,
never guessed), allergens (the combined convenience field:
contains names followed by may-contain names marked "(May Contain)"
where the channel supplies that marking), allergen_warnings (verbatim), full nutrition panel and
the complete raw payload per product in `expansion/expansion_raw.jsonl`.

Per-entry fields added 2026-11-30 (each holds only what the source states
for THAT product; a text repeated on other entries is still kept on every
entry it belongs to — repetition is never a reason to drop):
| Field | Meaning | Source |
|---|---|---|
| description | The product's own description text | LI `description`; Scanbuy `productDescription` |
| claims | Names of claims/badges applying to this product | LI otherSection claims; Scanbuy `product_badges` |
| claims_detail | Each claim's name with its full description text | LI otherSection claims |
| advisories | Advisory statements (e.g. Storage Instructions) | LI advisorySection |
| usage_instructions | Usage/handling instructions | LI usageSection |
| ingredient_note | Footnotes attached to the ingredient list | Scanbuy `ingredient_note` |
| fda_allergen_statement | The FDA allergen statement as served with this product | Scanbuy `allergen_fda_statement` |
| statement | The product page's own statement text | Scanbuy `statement` |
| source_channel / source_url | Where this entry came from | crawl record |
| consensus | Whether an independent second channel agrees (Tesco cross-check) | cross-check |

Shared definitions and vocabularies are explained in
`expansion/DEFINITIONS.md` — a glossary only; entries keep their own copies.

Rules:
- A field is filled only from the source's own corresponding field. Never inferred.
- Raw payloads are the permanent record. Any flattening/schema fix is
  reprocessing from raw — no source is ever refetched for a schema change.
