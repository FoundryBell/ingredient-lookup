#!/usr/bin/env python3
"""Build merged UPC/name/ingredients file from USDA Branded + Open Food Facts.
Streaming throughout; intermediate deduped CSVs on disk, only UPC key sets in RAM.
Normalization: digits only, strip leading zeros, zero-pad to 13 (GTIN-13 form).
Codes longer than 13 digits are kept as-is after stripping leading zeros (then re-padded to their own length is a no-op)."""
import csv, gzip, json, sys, os

SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "src")
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
csv.field_size_limit(sys.maxsize)

def norm(code):
    if code is None:
        return None
    d = "".join(ch for ch in str(code) if ch.isdigit())
    d = d.lstrip("0")
    if not d:
        return None
    if len(d) < 13:
        d = d.zfill(13)
    return d

stats = {}

# ---------- Stage 1: USDA branded_food.csv -> dedupe latest fdc_id per UPC ----------
best = {}  # upc -> (fdc_id, brand, ingredients)
total = us_market = 0
with open(f"{SRC}/branded_food.csv", newline="", encoding="utf-8", errors="replace") as f:
    r = csv.DictReader(f)
    for row in r:
        total += 1
        mc = (row.get("market_country") or "").strip()
        if mc not in ("United States", "US"):
            continue
        us_market += 1
        if (row.get("discontinued_date") or "").strip():
            continue
        upc = norm(row.get("gtin_upc"))
        if not upc:
            continue
        try:
            fid = int(row["fdc_id"])
        except Exception:
            continue
        cur = best.get(upc)
        if cur is None or fid > cur[0]:
            brand = (row.get("brand_name") or row.get("brand_owner") or "").strip()
            best[upc] = (fid, brand, (row.get("ingredients") or "").strip())
stats["usda_records_total"] = total
stats["usda_us_market_records"] = us_market
stats["usda_distinct_upc_current_us"] = len(best)

# descriptions from food.csv for kept fdc_ids only
want = {v[0] for v in best.values()}
desc = {}
with open(f"{SRC}/food.csv", newline="", encoding="utf-8", errors="replace") as f:
    r = csv.DictReader(f)
    for row in r:
        try:
            fid = int(row["fdc_id"])
        except Exception:
            continue
        if fid in want:
            desc[fid] = (row.get("description") or "").strip()

usda_rows = 0
usda_no_ing = 0
with open(f"{OUT}/usda_dedup.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["upc", "product_name", "brand", "ingredients"])
    for upc, (fid, brand, ing) in best.items():
        if not ing:
            usda_no_ing += 1
            continue
        name = desc.get(fid, "")
        if not name:
            continue
        w.writerow([upc, name, brand, ing])
        usda_rows += 1
stats["usda_rows_kept_with_ingredients_and_name"] = usda_rows
stats["usda_distinct_upc_dropped_empty_ingredients"] = usda_no_ing
del best, desc, want
print("STAGE1 USDA done", json.dumps(stats), flush=True)

# ---------- Stage 2: OFF CSV.gz -> US + ingredients, dedupe by UPC ----------
off_total = off_us = off_us_ing = 0
seen = set()
with gzip.open(f"{SRC}/off_products.csv.gz", "rt", encoding="utf-8", errors="replace", newline="") as f, \
     open(f"{OUT}/off_filtered.csv", "w", newline="", encoding="utf-8") as out:
    r = csv.DictReader(f, delimiter="\t")
    need = {"code", "product_name", "brands", "countries_en", "ingredients_text"}
    missing = need - set(r.fieldnames or [])
    if missing:
        print("OFF MISSING COLUMNS:", missing, "HAVE:", r.fieldnames, flush=True)
        sys.exit(2)
    w = csv.writer(out)
    w.writerow(["upc", "product_name", "brand", "ingredients"])
    for row in r:
        off_total += 1
        countries = row.get("countries_en") or ""
        if "United States" not in countries:
            continue
        off_us += 1
        ing = (row.get("ingredients_text") or "").strip()
        if not ing:
            continue
        off_us_ing += 1
        upc = norm(row.get("code"))
        if not upc or upc in seen:
            continue
        seen.add(upc)
        w.writerow([upc, (row.get("product_name") or "").strip(), (row.get("brands") or "").strip(), ing])
stats["off_rows_total"] = off_total
stats["off_us_rows"] = off_us
stats["off_us_rows_with_ingredients"] = off_us_ing
stats["off_us_distinct_upc_with_ingredients"] = len(seen)
print("STAGE2 OFF done", json.dumps(stats), flush=True)

# ---------- Stage 3: merge, USDA wins ----------
usda_upcs = set()
off_upcs = set()
with open(f"{OUT}/off_filtered.csv", newline="", encoding="utf-8") as of:
    for row in csv.DictReader(of):
        off_upcs.add(row["upc"])
merged_path = f"{OUT}/merged_upc_name_ingredients.csv"
overlap = off_only = 0
with open(f"{OUT}/usda_dedup.csv", newline="", encoding="utf-8") as uf, \
     open(f"{OUT}/off_filtered.csv", newline="", encoding="utf-8") as of, \
     open(merged_path, "w", newline="", encoding="utf-8") as mf:
    w = csv.writer(mf)
    w.writerow(["upc", "product_name", "brand", "ingredients", "source"])
    ur = csv.DictReader(uf)
    usda_final = 0
    for row in ur:
        usda_upcs.add(row["upc"])
        usda_final += 1
        src_label = "USDA+OFF" if row["upc"] in off_upcs else "USDA"
        w.writerow([row["upc"], row["product_name"], row["brand"], row["ingredients"], src_label])
    orr = csv.DictReader(of)
    for row in orr:
        if row["upc"] in usda_upcs:
            overlap += 1
            continue
        w.writerow([row["upc"], row["product_name"], row["brand"], row["ingredients"], "OFF"])
        off_only += 1
stats["overlap_upcs_usda_wins"] = overlap
stats["off_only_rows"] = off_only
stats["usda_rows_in_merged"] = usda_final
stats["merged_total"] = usda_final + off_only
print("STAGE3 MERGE done", json.dumps(stats), flush=True)

with open(f"{OUT}/stats.json", "w") as f:
    json.dump(stats, f, indent=2)
print(json.dumps(stats, indent=2))
