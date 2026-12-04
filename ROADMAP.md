# Roadmap

## Now

1. **Finish the correction sweep.** One pass over the whole database, one
   candidate at a time, 100% cold re-read of edited rows. A clean base
   matters more than any feature built on top of it.
2. **Enrichment.** Brand hierarchy (brand, sub-brand, functional name,
   flavour, net content per docs/SCHEMA.md), full nutrition by USDA join,
   allergens / may-contain / facility warnings strictly from what the
   source states for that product. Blank means not stated, never guessed.
3. **Per-ingredient evidence summaries.** For each ingredient: what it is,
   documented benefits, potential harms, and who they matter for
   (allergies, pregnancy, children, common conditions, medication
   interactions where the evidence is solid). Every claim carries a
   source. Where the evidence is contested, say so. No single score.

## Next

4. **Barcode input in the web app.** Camera scanning on device, falling
   back to typed UPC. The lookup itself is already fast; the work is the
   scanning UX and the not-found flow.
5. **Full database packaging.** The 530k-row file as a versioned download
   (release asset, not a repo file), plus a small API the web app reads.
6. **Personal relevance filters.** A user profile (allergens, ingredients
   they avoid, conditions) that flags matches on a product page. Matching
   only: the app reports what is in the product, it does not diagnose.

## Later

7. Non-food coverage: personal care and anything that touches skin, same
   schema, same rules.
8. Manufacturer-fed expansion (SmartLabel-type pages), matched by barcode,
   kept separate until a second source agrees, then merged.

## Not doing

- A single health score. It hides exactly the judgement the user came for.
- Guessing at missing data. A blank field is honest; an invented one is not.
- Brand partnerships that affect what a product page says.
