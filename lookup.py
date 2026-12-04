#!/usr/bin/env python3
"""Ingredient lookup CLI.

Look up a packaged product by UPC, search by product name, or find every
product that contains a given ingredient.

Reads the sample database by default (data/sample_products.csv). Point
--db at the full merged database (CSV or CSV.gz) to search all 530k+
products.

Examples:
    python3 lookup.py 0027000380642
    python3 lookup.py --name "crushed tomatoes"
    python3 lookup.py --ingredient "citric acid"
"""
import argparse
import csv
import gzip
import os
import sys

csv.field_size_limit(sys.maxsize)

DEFAULT_DB = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          "data", "sample_products.csv")


def open_db(path):
    if path.endswith(".gz"):
        return gzip.open(path, "rt", encoding="utf-8", errors="replace", newline="")
    return open(path, encoding="utf-8", errors="replace", newline="")


def load(path):
    with open_db(path) as f:
        return list(csv.DictReader(f))


def split_ingredients(text):
    """Split a label ingredient list into individual ingredients.

    Label lists are comma separated, with sub-ingredients in parentheses
    or brackets. This splits on top-level commas only, so a parenthesised
    sub-list stays with its parent ingredient.
    """
    parts, depth, current = [], 0, []
    for ch in text or "":
        if ch in "([":
            depth += 1
        elif ch in ")]":
            depth = max(0, depth - 1)
        if ch == "," and depth == 0:
            parts.append("".join(current).strip())
            current = []
        else:
            current.append(ch)
    tail = "".join(current).strip()
    if tail:
        parts.append(tail)
    return [p for p in parts if p]


def by_upc(rows, upc):
    wanted = "".join(ch for ch in upc if ch.isdigit())
    for row in rows:
        code = "".join(ch for ch in row["upc"] if ch.isdigit())
        if code.lstrip("0") == wanted.lstrip("0"):
            return row
    return None


def by_name(rows, query):
    q = query.lower()
    return [r for r in rows if q in (r["product_name"] or "").lower()]


def by_ingredient(rows, query):
    q = query.lower()
    return [r for r in rows if q in (r["ingredients"] or "").lower()]


def show(row):
    name = row["product_name"].strip() or "(unnamed product)"
    print(f"{name}")
    if row["brand"].strip():
        print(f"Brand: {row['brand']}")
    print(f"UPC: {row['upc']}  Source: {row['source']}")
    print("Ingredients:")
    for i, part in enumerate(split_ingredients(row["ingredients"]), 1):
        print(f"  {i}. {part}")
    if (row.get("allergens") or "").strip():
        print(f"Allergens: {row['allergens']}")
    if (row.get("may_contain") or "").strip():
        print(f"May contain: {row['may_contain']}")


def main(argv=None):
    ap = argparse.ArgumentParser(description="Food ingredient lookup")
    ap.add_argument("upc", nargs="?", help="UPC / barcode to look up")
    ap.add_argument("--name", help="search product names for this text")
    ap.add_argument("--ingredient", help="find products containing this ingredient")
    ap.add_argument("--db", default=DEFAULT_DB, help="database CSV or CSV.gz")
    ap.add_argument("--limit", type=int, default=20, help="max search results")
    args = ap.parse_args(argv)

    rows = load(args.db)

    if args.upc:
        row = by_upc(rows, args.upc)
        if row is None:
            print(f"No product found for UPC {args.upc}", file=sys.stderr)
            return 1
        show(row)
        return 0

    if args.name or args.ingredient:
        results = (by_name(rows, args.name) if args.name
                   else by_ingredient(rows, args.ingredient))
        if not results:
            print("No matches.", file=sys.stderr)
            return 1
        for row in results[:args.limit]:
            show(row)
            print()
        if len(results) > args.limit:
            print(f"... and {len(results) - args.limit} more "
                  f"({len(results)} total, raise --limit to see them)")
        return 0

    ap.print_help()
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
