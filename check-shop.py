#!/usr/bin/env python3
"""Pre-deploy checks for highendfire.com.au. Read-only: it never edits a file.

Run from the repo root before pushing (release.sh runs it):  python3 check-shop.py
Exit 0 = safe to push, 1 = at least one ERROR. WARNs don't block.

Checks:
  1. The $3,000 enquiry threshold is the same in every copy (js/cart.js x2,
     api/_catalog.js x2, build-merchant-feed.py). Checkout and feed must agree.
  2. Every product in the Merchant feed has the same price as shop.html
     (a feed/page mismatch is a top Merchant Center disapproval cause).
  3. Every product has its /products/<slug>.html page.
  4. Every id in products-sale.json is a real product.
  5. catalogue.json matches shop.html (run build-catalogue-json.py).
  6. Off-site copies that still hold their own prices (story graphics, show
     price tags) agree with the site. WARN only: a show price can be deliberate.
  7. The local checkout isn't behind origin/main.
Added 22 Nov 2026 (AI ecosystem audit, Week 2).
"""
import csv
import importlib.util
import json
import os
import re
import subprocess
import sys

REPO = os.path.dirname(os.path.abspath(__file__))
HOME = os.path.expanduser("~")
errors, warns = [], []


def rd(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


spec = importlib.util.spec_from_file_location("bpp", os.path.join(REPO, "build-product-pages.py"))
bpp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(bpp)
products = bpp.parse_products(bpp.load_catalogue())
prices = {s: p["price"] for s, p in products.items()}

# 1. thresholds
found = []
for rel in ("js/cart.js", "api/_catalog.js", "build-merchant-feed.py"):
    for m in re.finditer(r"(?:ORDER_)?ENQUIRY_THRESHOLD\s*=\s*(\d+)", rd(rel)):
        found.append((rel, int(m.group(1))))
if len({v for _, v in found}) > 1:
    errors.append("enquiry thresholds disagree: " + ", ".join(f"{r}={v}" for r, v in found))
elif not found:
    warns.append("no ENQUIRY_THRESHOLD found (renamed?)")

# 2. feed vs page
feed = rd("feeds/products.xml")
for item in re.findall(r"<item>(.*?)</item>", feed, re.S):
    gid = re.search(r"<g:id>([^<]+)</g:id>", item)
    gp = re.search(r"<g:price>([\d.]+) AUD</g:price>", item)
    sp = re.search(r"<g:sale_price>([\d.]+) AUD</g:sale_price>", item)
    if not gid or not gp:
        continue
    slug = gid.group(1)
    charged = float(sp.group(1)) if sp else float(gp.group(1))
    if slug not in prices:
        errors.append(f"feed has {slug}, which isn't in shop.html")
    elif round(charged) != prices[slug]:
        errors.append(f"feed price for {slug} is {charged:.0f}, shop.html says {prices[slug]} "
                      "(run build-merchant-feed.py)")

# 3. product pages
for slug in products:
    if not os.path.exists(os.path.join(REPO, "products", f"{slug}.html")):
        errors.append(f"missing products/{slug}.html (run build-product-pages.py)")

# 4. sales file
if os.path.exists(os.path.join(REPO, "products-sale.json")):
    for sid in json.loads(rd("products-sale.json") or "{}"):
        if sid.startswith("_"):
            continue  # documentation keys, skipped by apply-sales.py too
        if sid not in products:
            errors.append(f"products-sale.json names {sid}, which isn't a product")

# 5. catalogue.json fresh
cat_path = os.path.join(REPO, "catalogue.json")
if not os.path.exists(cat_path):
    errors.append("catalogue.json missing (run build-catalogue-json.py)")
else:
    cat = {r["slug"]: r for r in json.loads(rd("catalogue.json"))["products"]}
    stale = [s for s in products if s not in cat
             or cat[s]["price"] != (None if products[s]["enquiry"] else prices[s])
             or cat[s]["stock"] != products[s]["stock"]] + [s for s in cat if s not in products]
    if stale:
        errors.append(f"catalogue.json is stale for {len(stale)} product(s), e.g. {stale[0]} "
                      "(run build-catalogue-json.py)")

# 5b. slabs are sold by enquiry, so none may show a price (Jonathon, 28 Dec 2026)
for s, p in products.items():
    slab = "graded" in p["tags"] or re.search(r"\b(PSA|BGS|CGC)\s?\d", f'{p["name"]} {p["condition"]}', re.I)
    if slab and not p["enquiry"]:
        errors.append(f"{s} is a slab with a price: add data-enquiry-only=\"1\" and \"Enquire for price\" in shop.html")
    # nothing sold by enquiry may carry a figure, even in the page code
    if p["price"] and (slab or p["enquiry"] or p["price"] > bpp.ENQUIRY_THRESHOLD):
        errors.append(f"{s} is sold by enquiry but carries a figure: in shop.html take data-product-price out of its "
                      "card, set data-enquiry-only=\"1\" and show \"Enquire for price\"")
    if not slab and not p["enquiry"] and not p["price"]:
        errors.append(f"{s} has no data-product-price, so it can't be sold")

# 6. off-site copies
story = os.path.join(HOME, "claude", "hef-story-sealed", "products.json")
if os.path.exists(story):
    for row in json.load(open(story, encoding="utf-8")):
        s = row.get("slug")
        if prices.get(s) and row.get("price") != prices[s]:
            warns.append(f"hef-story-sealed: {s} is ${row.get('price')} in the story, ${prices[s]} on the site "
                         "(run hef-story-sealed/sync-prices.py)")
labels = os.path.join(HOME, "claude", "hef-labels", "cards-show.csv")
if os.path.exists(labels):
    import html as _html
    words = lambda s: set(re.findall(r"[a-z0-9]+", _html.unescape(s).lower()))
    by_name = {p["name"]: p["price"] for p in products.values() if p["price"]}  # slabs have none
    with open(labels, newline="", encoding="utf-8") as f:
        for row in csv.reader(f):
            if len(row) < 2 or not row[0].strip().isdigit():
                continue
            label_price, text = int(row[0]), row[-1].strip().lower()  # price,cert,card
            hits = [n for n in by_name if words(text) and words(text) <= words(n)]
            if len(hits) == 1 and by_name[hits[0]] != label_price:
                warns.append(f"hef-labels/cards-show.csv: '{row[-1].strip()}' tag says ${label_price}, "
                             f"site says ${by_name[hits[0]]} (fine if it's a show price)")

# 7. behind origin
subprocess.run(["git", "fetch", "-q", "origin"], cwd=REPO, capture_output=True, timeout=30)
behind = subprocess.run(["git", "rev-list", "--count", "HEAD..origin/main"], cwd=REPO,
                        capture_output=True, text=True).stdout.strip()
if behind and behind != "0":
    errors.append(f"local main is {behind} commit(s) behind origin/main: run `git pull --rebase` first")

print(f"Checked {len(products)} products.")
for w in warns:
    print(f"  WARN  {w}")
for e in errors:
    print(f"  ERROR {e}")
print("PASS: safe to push." if not errors else f"FAIL: {len(errors)} error(s). Fix before pushing.")
sys.exit(1 if errors else 0)
