#!/usr/bin/env python3
"""Write catalogue.json: shop.html's products as plain data for everything that
lives OUTSIDE this repo (price tags in ~/claude/hef-labels, IG story graphics in
~/claude/hef-story-sealed, FireList, the deal hunter's appraise step).

shop.html stays the only place a price is authored. Off-site tools read this file
instead of keeping hand-copied prices, which is how the story graphics ended up
$15 below the site after the 19 Oct price raise.

Run from the repo root (release.sh runs it):  python3 build-catalogue-json.py
Uses build-product-pages.py's parser so there is one definition of a product.
Added 22 Nov 2026 (AI ecosystem audit, Week 2).
"""
import importlib.util
import json
import os
from datetime import date

REPO = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(REPO, "catalogue.json")
SITE = "https://highendfire.com.au"


def load_parser():
    spec = importlib.util.spec_from_file_location(
        "build_product_pages", os.path.join(REPO, "build-product-pages.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def build():
    pp = load_parser()
    products = pp.parse_products(pp.load_catalogue())
    rows = []
    for slug, p in products.items():
        rows.append({
            "slug": slug,
            "name": p["name"],
            "title": p["title"],
            "section": p["section"],
            "set": p["set"],
            "condition": p["condition"],
            # what the customer is charged; null when the shop says "Enquire for price"
            "price": None if p["enquiry"] else p["price"],
            "rrp": p["rrp"] or None,       # regular price while on sale, else null
            "stock": p["stock"],
            "sold": p["stock"] == 0,
            "enquiry_only": p["enquiry"],
            "image": p["image"],
            "url": f"{SITE}/products/{slug}",
        })
    rows.sort(key=lambda r: r["slug"])
    data = {"source": "shop.html", "generated": date.today().isoformat(),
            "count": len(rows), "products": rows}
    new = json.dumps(data, indent=1, ensure_ascii=False) + "\n"
    old = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
    # Don't churn the file (and the git diff) when only the date would change.
    if old and json.loads(old).get("products") == rows:
        print(f"catalogue.json unchanged ({len(rows)} products)")
        return
    with open(OUT, "w", encoding="utf-8") as f:
        f.write(new)
    print(f"catalogue.json written ({len(rows)} products)")


if __name__ == "__main__":
    build()
