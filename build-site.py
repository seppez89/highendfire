#!/usr/bin/env python3
"""Rebuild every generated part of the site from the catalogue in shop.html.

    python3 build-site.py

Run it after ANY edit to a product card. shop.html is the only place products
are authored; this script copies them out to:

  - index.html              featured row, category tiles, old-link redirects
  - shop.html               header, footer, filter bar, structured data
  - <category>.html         one page per entry in CATEGORIES, plus sold.html
  - products/<slug>.html    via build-product-pages.py
  - videos.html             the YouTube Shorts (site_content.py SHORTS)
  - slab-rail.html          the plain list of slabs on the rail (RAIL), plus the
                            doorway to it on the homepage and the button on
                            /graded-cards
  - sitemap.xml             the shop + category + videos URLs
  - the other hand-written pages (sell, firelist, legal, blog ...): their
    menu, the contact bar at the top of the header, the First dibs signup
    and the footer

Anything between <!-- BUILD:x --> markers is overwritten on every run.
The site header and footer are hand-edited in index.html (the master copy).
"""
import datetime, html, importlib.util, json, os, re, sys

REPO = os.path.dirname(os.path.abspath(__file__))
SITE = "https://highendfire.com.au"

_spec = importlib.util.spec_from_file_location(
    "bpp", os.path.join(REPO, "build-product-pages.py"))
bpp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(bpp)

# ---------------------------------------------------------------------------
# What goes where. Edit these lists, then re-run.
# ---------------------------------------------------------------------------

# Homepage "Featured pieces" row, in this order. Sold-out or missing slugs are
# skipped and the row is topped up from the catalogue, so it never shows gaps.
FEATURED = [
    "charizard-092-stormfront-jp-psa10",
    "mew-ex-232",
    "sv10-destined-rivals-booster-box",
    "gengar-mimikyu-gx-53-team-up",
    "25th-anniversary-collection-s8a-booster-box-jp",
    "mewtwo-holo-delta-species-psa9",
    "rayquaza-vmax-tg20-silver-tempest",
    "gyarados-6-base-set",
]
FEATURED_COUNT = 8

# Category pages. `match` decides membership from the card's section (which
# block of shop.html it sits in) and its data-tags attribute.
CATEGORIES = [
    dict(slug="pokemon-cards", chip="Pokemon", tile="Pokemon Cards",
         title="Rare Pokemon Cards for Sale Adelaide | High End Fire",
         h1='RARE <span class="gradient-text">POKEMON</span> CARDS',
         desc="Rare Pokemon cards for sale in Australia: vintage WOTC holos, Japanese exclusives, modern chase cards and sealed boxes. $10 tracked shipping.",
         intro="Vintage WOTC holos, Japanese exclusives, modern chase cards and sealed booster boxes. Each piece is hand-picked by a collector in Adelaide and ships tracked for $10 Australia-wide.",
         match=lambda p: p["section"] == "pokemon"),
    dict(slug="sealed-pokemon", chip="Sealed", tile="Sealed Boxes",
         title="Pokemon Booster Boxes Adelaide | Sealed Pokemon Australia",
         h1='SEALED <span class="gradient-text">BOOSTER BOXES</span>',
         desc="Factory-sealed Pokemon booster boxes, Elite Trainer Boxes and bundles, English and Japanese. In stock in Adelaide, $10 tracked shipping Australia-wide.",
         intro="Factory-sealed English and Japanese booster boxes, Elite Trainer Boxes and bundles. In stock in Adelaide and shipped tracked for $10 anywhere in Australia. Dispatched within 1 business day of cleared payment, with worldwide delivery from $50 AUD.",
         match=lambda p: p["section"] == "pokemon" and "sealed" in p["tags"]),
    dict(slug="graded-cards", chip="Graded", tile="PSA Graded",
         title="PSA Graded Pokemon Cards Australia | High End Fire",
         h1='PSA GRADED POKEMON CARDS <span class="gradient-text">FOR SALE</span> IN AUSTRALIA',
         desc="PSA graded Pokemon cards for sale in Australia from Adelaide. Every slab photographed, sold by enquiry, PSA cert on the label, tracked shipping $10 AUD.",
         intro="PSA graded Pokemon cards from High End Fire in Adelaide are sold by enquiry, plus Dragon Ball and One Piece slabs. Every slab is photographed, and you can ask for more photos or a video. Each PSA cert number on the label can be checked on PSA's website. Australian orders ship tracked for $10 AUD.",
         match=lambda p: "graded" in p["tags"]),
    dict(slug="japanese-pokemon-cards", chip="Japanese", tile="Japanese",
         title="Japanese Pokemon Cards Adelaide | High End Fire",
         h1='JAPANESE <span class="gradient-text">POKEMON</span> CARDS',
         desc="Japanese Pokemon cards and sealed booster boxes for sale in Australia: special art rares, promos, old-back vintage and Japan-only sets.",
         intro="Special art rares, promos, old-back vintage and sealed boxes from Japanese sets, including releases that never came out in English. Many collectors rate Japanese print quality highly, and Australian orders ship tracked for $10 AUD.",
         match=lambda p: p["section"] == "pokemon" and "japanese" in p["tags"]),
    dict(slug="vintage-pokemon-cards", chip="Vintage", tile="Vintage WOTC",
         title="Vintage & Old Pokemon Cards Australia | High End Fire",
         h1='VINTAGE AND OLD <span class="gradient-text">POKEMON</span> CARDS',
         desc="Old Pokemon cards for sale in Australia: Base Set, Jungle, Fossil and Neo holos from 1996 to 2003, plus Japanese old-back cards. Each single photographed.",
         intro="Old Pokemon cards from Base Set, Jungle, Fossil, Team Rocket and the Neo era, plus Japanese old-back cards. The original run, from 1996 to 2003. These cards are over twenty years old, so condition varies and drives the price, and Australian orders ship tracked for $10 AUD.",
         match=lambda p: p["section"] == "pokemon" and "vintage" in p["tags"]),
    dict(slug="dragon-ball-cards", chip="Dragon Ball", tile="Dragon Ball",
         title="Dragon Ball Fusion World Cards Australia | High End Fire",
         h1='DRAGON BALL <span class="gradient-text">TCG</span>',
         desc="Dragon Ball Super Card Game Fusion World singles for sale in Australia: secret rares, alt arts, gold energy markers and PSA slabs.",
         intro="Dragon Ball Super Card Game: Fusion World singles. Secret rares, alternate arts, gold energy markers and graded top prizes.",
         match=lambda p: p["section"] == "dragonball"),
    dict(slug="one-piece-cards", chip="One Piece", tile="One Piece", face="op-romance-dawn-blue",
         title="One Piece Card Game Australia | High End Fire",
         h1='ONE PIECE <span class="gradient-text">TCG</span>',
         desc="One Piece Card Game for sale in Australia: PSA graded singles and sealed first-wave boxes, shipped tracked from Adelaide.",
         intro="One Piece Card Game singles and sealed product, including first-wave boxes.",
         match=lambda p: p["section"] == "onepiece"),
]

SOLD = dict(slug="sold", chip="Sold", tile="Sold Archive",
            title="Sold Pokemon Cards Archive | High End Fire",
            h1='SOLD <span class="gradient-text">ARCHIVE</span>',
            desc="Rare Pokemon, Dragon Ball and One Piece cards previously sold by High End Fire in Australia, with the price each piece was listed at.",
            intro="Pieces that have found a new home. The price shown is what each one was listed at. Want something similar? Get in touch and I'll keep an eye out.")

# Old homepage anchors that people and other sites still link to.
LEGACY_ANCHORS = {"pokemon": "/pokemon-cards", "dragonball": "/dragon-ball-cards",
                  "onepiece": "/one-piece-cards", "retro": "/shop",
                  "reviews": "/#about"}

# Hand-written pages that get the master contact bar, First dibs signup and
# footer. Each is tagged firstdibs-<page> in Brevo. (table.html and review.html
# are full-screen show-table pages with no site layout, so they're left out.)
CHROME_SYNC = {"sell.html": "sell", "sell-psa-slabs-adelaide.html": "sell-psa-slabs",
               "card-insurance-valuations.html": "card-insurance",
               "firelist.html": "firelist",
               "vendor-editing.html": "vendor-editing", "legal.html": "legal",
               "privacy.html": "privacy", "refund.html": "refund", "terms.html": "terms",
               "success.html": "success", "sell-thanks.html": "sell-thanks",
               "about.html": "about", "facts.html": "facts",
               "blog/index.html": "blog",
               "blog/japanese-vs-english-pokemon-cards.html": "blog-japanese-vs-english",
               "blog/pokemon-30th-anniversary.html": "blog-30th-anniversary",
               "blog/romance-dawn-blue-bottom-why-it-moved.html": "blog-blue-bottom"}

# Hand-written pages whose menu links are kept in step with the master header.
NAV_SYNC = ["sell.html", "sell-psa-slabs-adelaide.html", "card-insurance-valuations.html", "firelist.html", "vendor-editing.html", "legal.html",
            "privacy.html", "refund.html", "terms.html", "about.html", "facts.html", "blog/index.html",
            "blog/japanese-vs-english-pokemon-cards.html",
            "blog/pokemon-30th-anniversary.html",
            "blog/romance-dawn-blue-bottom-why-it-moved.html"]


# ---------------------------------------------------------------------------
# helpers
# ---------------------------------------------------------------------------

def read(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


def write(rel, text):
    with open(os.path.join(REPO, rel), "w", encoding="utf-8") as f:
        f.write(text)


def region(s, name, content, rel):
    """Replace what sits between <!-- BUILD:name --> and <!-- /BUILD:name -->."""
    pat = re.compile(r'(<!-- BUILD:%s -->)(.*?)([ \t]*<!-- /BUILD:%s -->)' % (name, name), re.S)
    if not pat.search(s):
        sys.exit(f"!! {rel} has lost its <!-- BUILD:{name} --> markers. Nothing written.")
    return pat.sub(lambda m: m.group(1) + "\n" + content.rstrip("\n") + "\n" + m.group(3), s, count=1)


def card(p):
    """A product card ready to drop into any page: asset paths made root-relative."""
    b = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', p["block"])
    b = re.sub(r'data-product-image="(?!https?:|/)', 'data-product-image="/', b)
    sc = bpp._content()
    aka = bpp.aka_for(p["slug"], p, sc)
    alias = bpp.search_alias_for(p["slug"], sc)
    alt = bpp.image_alt_for(bpp.strip_tags(p["title"]), aka, alias, p.get("condition") or "",
                            1, p["stock"] <= 0)
    return bpp.set_img_alt(b, alt)


def in_stock(p):
    return p["stock"] > 0


def thumb(p):
    return bpp.thumb_of(p)


def plain(t):
    return bpp.strip_tags(t)


def pieces(n):
    return f"{n} piece" + ("" if n == 1 else "s")


# ---------------------------------------------------------------------------
# shared blocks
# ---------------------------------------------------------------------------

def filterbar(active, counts):
    """Category chips (real links, so every category is one click from any
    other) plus the price and sort controls that js/shop.js drives."""
    chips = [("shop", "All", "/shop")] + [(c["slug"], c["chip"], "/" + c["slug"]) for c in CATEGORIES]
    out = ['      <div class="filterbar">',
           '        <nav class="chips" aria-label="Browse by category">']
    for slug, label, href in chips:
        cur = ' is-active" aria-current="page' if slug == active else ""
        out.append(f'          <a class="chip{cur}" href="{href}">{label} <span class="chip__n">{counts[slug]}</span></a>')
    cur = ' is-active" aria-current="page' if active == "sold" else ""
    out.append(f'          <a class="chip chip--quiet{cur}" href="/sold">Sold <span class="chip__n">{counts["sold"]}</span></a>')
    out += ['        </nav>',
            '        <div class="toolbar" data-toolbar>',
            '          <div class="chips chips--price" role="group" aria-label="Filter by price">',
            '            <button type="button" class="chip is-active" data-price="all" aria-pressed="true">Any price</button>',
            '            <button type="button" class="chip" data-price="0-200" aria-pressed="false">Under $200</button>',
            '            <button type="button" class="chip" data-price="200-1000" aria-pressed="false">$200 to $1,000</button>',
            '            <button type="button" class="chip" data-price="1000-" aria-pressed="false">Over $1,000</button>',
            '          </div>',
            '          <label class="sort"><span class="sort__label">Sort</span>',
            '            <select class="sort__select" data-sort aria-label="Sort products">',
            '              <option value="featured">Featured</option>',
            '              <option value="price-asc">Price: low to high</option>',
            '              <option value="price-desc">Price: high to low</option>',
            '            </select>',
            '          </label>',
            f'          <span class="toolbar__count" data-count aria-live="polite">{pieces(counts[active])}</span>',
            '        </div>',
            '      </div>']
    return "\n".join(out)


def list_ld(name, url, crumbs, items):
    crumb = {"@context": "https://schema.org", "@type": "BreadcrumbList",
             "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                                 for i, (n, u) in enumerate(crumbs)]}
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": name, "url": SITE + url,
           "numberOfItems": len(items),
           "itemListElement": [{"@type": "ListItem", "position": i + 1,
                                "url": f"{SITE}/products/{p['slug']}", "name": p["name"]}
                               for i, p in enumerate(items)]}
    dump = lambda d: json.dumps(d, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    store = bpp.store_ld()
    return ('  <script type="application/ld+json">\n  %s\n  </script>\n'
            '  <script type="application/ld+json">\n  %s\n  </script>\n'
            '  <script type="application/ld+json">\n  %s\n  </script>' % (dump(crumb), dump(lst), dump(store)))


def faq_ld_script(slug):
    """Visible FAQ is injected separately. This is only the JSON-LD script tag."""
    block = faq_ld(slug)
    return block + ("\n" if block else "")


def faq_ld(slug):
    """FAQPage JSON-LD for a category, or empty if that page has no FAQ."""
    faqs = bpp._content().CATEGORY_FAQS.get(slug) if hasattr(bpp._content(), "CATEGORY_FAQS") else None
    if not faqs:
        return ""
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    data = {"@context": "https://schema.org", "@type": "FAQPage",
            "mainEntity": [{"@type": "Question", "name": q,
                            "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                           for q, a in faqs]}
    dump = json.dumps(data, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    return '  <script type="application/ld+json">\n  %s\n  </script>' % dump


def collection_graph_ld(cat, items, crumbs):
    """Connected CollectionPage graph for a category listing."""
    url = f"{SITE}/{cat['slug']}"
    page_id, crumb_id = url + "#webpage", url + "#breadcrumb"
    list_id, faq_id = url + "#itemlist", url + "#faq"
    store = bpp.store_ld()
    store.pop("@context", None)
    faqs = bpp._content().CATEGORY_FAQS.get(cat["slug"], [])
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            store,
            {
                "@type": "CollectionPage",
                "@id": page_id,
                "url": url,
                "name": cat["title"],
                "description": cat["desc"],
                "inLanguage": "en-AU",
                "dateModified": bpp._content().GRADED_UPDATED[0],
                "isPartOf": {"@id": f"{SITE}/#website"},
                "about": {"@id": f"{SITE}/#store"},
                "publisher": {"@id": f"{SITE}/#store"},
                "breadcrumb": {"@id": crumb_id},
                "mainEntity": {"@id": list_id},
                "hasPart": {"@id": faq_id} if faqs else None,
            },
            {
                "@type": "BreadcrumbList",
                "@id": crumb_id,
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                    for i, (n, u) in enumerate(crumbs)
                ],
            },
            {
                "@type": "ItemList",
                "@id": list_id,
                "name": cat["tile"],
                "url": url,
                "numberOfItems": len(items),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "url": f"{SITE}/products/{p['slug']}", "name": p["name"]}
                    for i, p in enumerate(items)
                ],
            },
        ],
    }
    if faqs:
        graph["@graph"].append({
            "@type": "FAQPage",
            "@id": faq_id,
            "url": url,
            "isPartOf": {"@id": page_id},
            "mainEntity": [
                {"@type": "Question", "name": q,
                 "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                for q, a in faqs
            ],
        })
    else:
        graph["@graph"][1].pop("hasPart", None)
    dump = json.dumps(graph, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    return '  <script type="application/ld+json">\n  %s\n  </script>' % dump


def vintage_graph_ld(cat, items):
    """One connected @graph for /vintage-pokemon-cards only."""
    url = f"{SITE}/{cat['slug']}"
    page_id, crumb_id = url + "#webpage", url + "#breadcrumb"
    list_id, faq_id = url + "#itemlist", url + "#faq"
    store = bpp.store_ld()
    store.pop("@context", None)
    crumbs = [("Home", "/"), ("Shop", "/shop"), (cat["tile"], "/" + cat["slug"])]
    faqs = bpp._content().CATEGORY_FAQS.get(cat["slug"], [])
    plain = lambda t: html.unescape(re.sub(r"<[^>]+>", "", t))
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            store,
            {
                "@type": "WebPage",
                "@id": page_id,
                "url": url,
                "name": cat["title"],
                "description": cat["desc"],
                "inLanguage": "en-AU",
                "dateModified": "2026-12-27",
                "isPartOf": {"@id": f"{SITE}/#website"},
                "about": {"@id": f"{SITE}/#store"},
                "publisher": {"@id": f"{SITE}/#store"},
                "breadcrumb": {"@id": crumb_id},
                "mainEntity": {"@id": list_id},
                "hasPart": {"@id": faq_id},
            },
            {
                "@type": "BreadcrumbList",
                "@id": crumb_id,
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u}
                    for i, (n, u) in enumerate(crumbs)
                ],
            },
            {
                "@type": "ItemList",
                "@id": list_id,
                "name": cat["tile"],
                "url": url,
                "numberOfItems": len(items),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "url": f"{SITE}/products/{p['slug']}", "name": p["name"]}
                    for i, p in enumerate(items)
                ],
            },
            {
                "@type": "FAQPage",
                "@id": faq_id,
                "url": url,
                "isPartOf": {"@id": page_id},
                "mainEntity": [
                    {"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": plain(a)}}
                    for q, a in faqs
                ],
            },
        ],
    }
    dump = json.dumps(graph, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    return '  <script type="application/ld+json">\n  %s\n  </script>' % dump


CATEGORY_PAGE = """<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- GENERATED by build-site.py from shop.html. Do not edit: change the
       product in shop.html or the page text in build-site.py, then re-run. -->
  <title>{title}</title>
  <meta name="description" content="{desc}">
  <link rel="canonical" href="{url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#e05c2a">

  <meta property="og:type" content="website">
  <meta property="og:site_name" content="High End Fire Collectables">
  <meta property="og:title" content="{title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{og_image}">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{og_image}">

{fonts_head}
  <link rel="stylesheet" href="/css/style.css">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="/images/favicon-16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/images/favicon-180.png">
  <link rel="manifest" href="/manifest.json">

{ld}
{faq_ld}
  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="/js/source-tracking.js"></script>
</head>
<body class="page-category">
  {header}

  <main>
  <section class="page-hero">
    <div class="container">
      <nav class="page-hero__crumbs" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/shop">Shop</a> / {crumb}</nav>
      <h1 class="page-hero__title">{h1}</h1>
      <p class="page-hero__intro">{intro}</p>
{hero_extra}{filterbar}
    </div>
  </section>

  <section class="products-section products-section--listing">
    <div class="container">
      <div class="products-grid">
{cards}      </div>
      <p class="listing-empty" data-empty hidden>Nothing in that price range here right now. <a href="/shop">See everything in stock</a>.</p>
      <p class="listing-outro">Looking for something specific, or want more photos of a piece? <a href="/#contact">Send an enquiry</a>. Want to <a href="/sell">sell Pokemon cards in Adelaide</a>? Get a free valuation.</p>
    </div>
  </section>
{guide}{faq}{firstdibs}
  </main>

  {footer}

  <script src="/js/cart.js"></script>
  <script src="/js/lightbox.js"></script>
  <script src="/js/main.js"></script>
  <script src="/js/shop.js"></script>
  <script src="/js/effects.js"></script>
  <script src="/js/watchlist.js" defer></script>
</body>
</html>
"""


def guide_block(slug):
    """The short buying guide under a category's grid (site_content.py GUIDES)."""
    g = bpp._content().GUIDES.get(slug)
    if not g:
        return ""
    title, parts = g
    cols = "\n".join(
        f'        <div class="listing-guide__item">\n'
        f'          <h3>{html.escape(h)}</h3>\n'
        f'          <p>{text}</p>\n'
        f'        </div>' for h, text in parts)
    extra = (vintage_facts_block() if slug == "vintage-pokemon-cards" else
             graded_facts_block() if slug == "graded-cards" else "")
    return f'''  <section class="listing-guide">
    <div class="container">
      <h2 class="listing-guide__title">{html.escape(title)}</h2>
{extra}      <div class="listing-guide__grid">
{cols}
      </div>
    </div>
  </section>
'''


def facts_table_block(rows, caption):
    """HTML key-facts table. Detail cells may contain the same links as GUIDES."""
    if not rows:
        return ""
    body = "\n".join(
        f'              <tr>\n'
        f'                <th scope="row">{html.escape(term)}</th>\n'
        f'                <td>{detail}</td>\n'
        f'              </tr>' for term, detail in rows)
    return f'''      <div class="facts-scroll">
        <table class="facts-table">
          <caption>{html.escape(caption)}</caption>
          <thead>
            <tr>
              <th scope="col">Fact</th>
              <th scope="col">Detail</th>
            </tr>
          </thead>
          <tbody>
{body}
          </tbody>
        </table>
      </div>
'''


def vintage_facts_block():
    """Key facts table for the vintage collection page. Copy lives in site_content.py."""
    sc = bpp._content()
    return facts_table_block(
        getattr(sc, "VINTAGE_KEY_FACTS", None),
        getattr(sc, "VINTAGE_KEY_FACTS_CAPTION",
                "Vintage Pokemon cards at High End Fire: key facts"))


def graded_facts_block():
    """Key facts table for the graded collection page. Copy lives in site_content.py."""
    sc = bpp._content()
    return facts_table_block(
        getattr(sc, "GRADED_KEY_FACTS", None),
        getattr(sc, "GRADED_KEY_FACTS_CAPTION",
                "PSA graded Pokemon cards at High End Fire: key facts"))


def faq_block(slug):
    """Visible FAQ under a category guide (site_content.py CATEGORY_FAQS)."""
    faqs = getattr(bpp._content(), "CATEGORY_FAQS", {}).get(slug)
    if not faqs:
        return ""
    heading = getattr(bpp._content(), "FAQ_HEADINGS", {}).get(
        slug, 'COMMON <span class="gradient-text">QUESTIONS</span>')
    items = "\n".join(
        f'        <details class="faq-item">\n'
        f'          <summary class="faq-item__question"><h3>{html.escape(q)}</h3></summary>\n'
        f'          <div class="faq-item__answer"><p>{a}</p></div>\n'
        f'        </details>' for q, a in faqs)
    return f'''  <section class="faq-section" id="faq">
    <div class="container">
      <div class="section-header">
        <span class="section-label">FREQUENTLY ASKED QUESTIONS</span>
        <h2 class="section-title title-underline">{heading}</h2>
      </div>
      <div class="faq-grid">
{items}
      </div>
    </div>
  </section>
'''.replace("{heading}", heading)


def category_page(cat, items, counts, header, footer):
    url = f"{SITE}/{cat['slug']}"
    og = next((f"{SITE}/{p['image'].lstrip('/')}" for p in items if p["image"]),
              f"{SITE}/images/og/og-option-b.jpg")
    vintage = cat["slug"] == "vintage-pokemon-cards"
    graded = cat["slug"] == "graded-cards"
    hero_extra = ""
    if vintage:
        updated = getattr(bpp._content(), "VINTAGE_UPDATED", None)
        if updated:
            iso, label = updated
            hero_extra = (f'      <p class="page-hero__updated"><time datetime="{html.escape(iso)}">'
                          f'{html.escape(label)}</time></p>\n')
    if graded:
        sc = bpp._content()
        updated = getattr(sc, "GRADED_UPDATED", None)
        if updated:
            iso, label = updated
            hero_extra += (f'      <p class="page-hero__updated"><time datetime="{html.escape(iso)}">'
                           f'{html.escape(label)}</time></p>\n')
        if any(p["slug"] in {s for _, s, _ in RAIL} for p in items):
            hero_extra += ('      <p style="margin:1.25rem 0 1.75rem;"><a class="btn btn--primary btn--lg" href="/slab-rail">See them on the rail</a> '
                           '<a class="btn btn--outline btn--lg" href="https://fireprice.vercel.app" target="_blank" rel="noopener">FirePrice AUD prices</a></p>\n')
    return CATEGORY_PAGE.format(
        fonts_head=bpp.FONTS_HEAD,
        title=html.escape(cat["title"]), desc=html.escape(cat["desc"], quote=True),
        url=url, og_image=og, header=header, footer=footer,
        ld=(vintage_graph_ld(cat, items) if vintage else
            collection_graph_ld(cat, items,
                                [("Home", "/"), ("Shop", "/shop"), (cat["tile"], "/" + cat["slug"])])
            if cat["slug"] == "graded-cards" else
            list_ld(cat["tile"], "/" + cat["slug"],
                    [("Home", "/"), ("Shop", "/shop"), (cat["tile"], "/" + cat["slug"])], items)),
        faq_ld=("" if vintage or cat["slug"] == "graded-cards" else faq_ld(cat["slug"])),
        crumb=html.escape(cat["tile"]), h1=cat["h1"], intro=html.escape(cat["intro"]),
        hero_extra=hero_extra,
        filterbar=filterbar(cat["slug"], counts), guide=guide_block(cat["slug"]),
        faq=faq_block(cat["slug"]),
        firstdibs=bpp.firstdibs_block("firstdibs-" + cat["slug"]),
        cards="".join(card(p) + "\n" for p in items))


# ---------------------------------------------------------------------------
# homepage blocks
# ---------------------------------------------------------------------------

# The swinging slab rail (/slab-rail). The page and js/slab-rail.js are made in
# the separate hef-slab-rail project; this keeps its plain list and the doorways
# in step with stock. A slab needs its cut-out pictures before it can go here.
# The slabs themselves are RAIL in site_content.py.
RAIL = [r[:3] for r in bpp._content().RAIL]

RAIL_STYLE = """<style>
.rail-door { display: grid; grid-template-columns: 236px 1fr; align-items: end; gap: 0 26px; position: relative; overflow: hidden; border-radius: var(--radius); background: radial-gradient(90% 120% at 40% 10%, #ee9a77, #e0835e 55%, #cf734f); color: #17110d; text-decoration: none; padding: 0 22px 0 36px; }
.rail-door::before { content: ""; position: absolute; left: 0; right: 0; top: 27px; height: 11px; background: linear-gradient(#8a5a12, #f6d87c 32%, #c98f2c 62%, #6e450c); box-shadow: 0 16px 14px -4px rgba(60, 20, 0, .35); }
.rail-door__text { padding: 64px 0 34px; }
.rail-door__title { font-family: var(--font-display); font-weight: 400; font-size: clamp(46px, 6vw, 76px); line-height: .88; margin: 0; }
.rail-door__text p { font-size: 17px; line-height: 1.5; margin: 14px 0 22px; max-width: 30ch; }
.rail-door__go { display: inline-flex; align-items: center; min-height: 52px; padding: 0 26px; border-radius: 10px; background: #17110d; color: #fff; font-weight: 700; font-size: 16px; transition: background-color .2s; }
.rail-door:hover .rail-door__go { background: #3a2c22; }
.rail-door:focus-visible { outline: 3px solid #fff; outline-offset: 4px; }
.rail-door__slabs { display: flex; justify-content: center; align-self: start; padding: 22px 0 24px; }
.rail-door__slabs img { flex: 0 1 200px; min-width: 0; width: 0; height: auto; aspect-ratio: 454 / 874; object-fit: contain; margin: 0 7px; transform-origin: 50% 1%; filter: drop-shadow(0 12px 12px rgba(60, 20, 0, .3)); animation: railsway 4.6s ease-in-out infinite alternate; }
.rail-door__slabs img:nth-child(2n) { animation-duration: 5.4s; animation-delay: -2.1s; }
.rail-door__slabs img:nth-child(3n) { animation-duration: 6.1s; animation-delay: -3.7s; }
@keyframes railsway { from { transform: rotate(-1.5deg); } to { transform: rotate(1.5deg); } }
@media (max-width: 860px) {
  .rail-door { display: flex; flex-direction: column; align-items: stretch; padding: 0 22px; }
  .rail-door__slabs { order: -1; justify-content: flex-start; padding-bottom: 0; margin-right: -80px; }
  .rail-door__slabs img { flex: 0 0 124px; }
  .rail-door__text { padding: 20px 0 26px; }
  .rail-door__go { width: 100%; justify-content: center; }
}
@media (prefers-reduced-motion: reduce) { .rail-door__slabs img { animation: none; } }
</style>"""


def rail_items(products):
    return [(i, s, n) for i, s, n in RAIL if s in products and in_stock(products[s])]


def rail_list(products):
    """One tile a slab, under the rail: what it is, its grade and cert, and its own page."""
    out = []
    for i, slug, _, name, grade, cert, line, colour in bpp._content().RAIL:
        p = products.get(slug)
        if not p or not in_stock(p):
            continue
        ask = p["enquiry"] or p["price"] > bpp.ENQUIRY_THRESHOLD
        n = html.escape(name)
        # keep "FP-001" on one line
        shown = re.sub(r"(\S+-\S+)", r'<span class="keep">\1</span>', n)
        out.append(
            f'        <li>\n'
            f'          <a class="tile" href="/products/{slug}" style="background:{colour}"><img src="/images/slab-rail/{i}-slab.webp" '
            f'alt="{n}, {grade}, front of the slab" width="454" height="874" loading="lazy"></a>\n'
            f'          <h3><a href="/products/{slug}">{shown}</a></h3>\n'
            f'          <p>{html.escape(line)}</p>\n'
            f'          <p>{grade}<br>Cert {cert}</p>\n'
            f'          <p class="cost">{"Enquire for price" if ask else f"${p['price']:,} AUD"}</p>\n'
            f'          <a class="turn" href="#{i}">Turn it over</a>\n'
            f'        </li>\n')
    return "".join(out) or '        <li><p>Every slab on the rail has sold.</p></li>\n'


def rail_ld(products):
    items = [products[s] for _, s, _ in rail_items(products)]
    url = SITE + "/slab-rail"
    page_id, crumb_id, list_id, faq_id = url + "#webpage", url + "#breadcrumb", url + "#itemlist", url + "#faq"
    store = bpp.store_ld()
    store.pop("@context", None)
    faqs = [
        ("What is the slab rail?",
         "The slab rail is a 3D view of PSA graded slabs currently listed by High End Fire. You can open a slab, turn it over and check the back before you enquire."),
        ("How do I buy a slab from the rail?",
         "Every slab is sold by enquiry. Open the slab page, ask for more photos or a video, then payment and delivery are arranged directly. No price is shown on the rail."),
        ("How do I check a PSA slab before I buy?",
         "Look up the certification number on PSA's website, compare the card and grade with the label, and ask for clear photos of both sides of the case."),
        ("What is the difference between PSA 10 and PSA 9?",
         "PSA 10 is Gem Mint, the top grade. PSA 9 is Mint, one step below. The full rules are on PSA's grading page."),
    ]
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            store,
            {
                "@type": "CollectionPage",
                "@id": page_id,
                "url": url,
                "name": "PSA Graded Slabs: Check Front and Back | High End Fire",
                "description": "Open PSA graded slabs in 3D, turn them over and check the back. A plain guide to checking a PSA slab before you buy. Adelaide, tracked shipping.",
                "inLanguage": "en-AU",
                "dateModified": "2026-12-28",
                "isPartOf": {"@id": f"{SITE}/#website"},
                "about": {"@id": f"{SITE}/#store"},
                "publisher": {"@id": f"{SITE}/#store"},
                "breadcrumb": {"@id": crumb_id},
                "mainEntity": {"@id": list_id},
                "hasPart": {"@id": faq_id},
            },
            {
                "@type": "BreadcrumbList",
                "@id": crumb_id,
                "itemListElement": [
                    {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
                    {"@type": "ListItem", "position": 2, "name": "PSA Graded", "item": SITE + "/graded-cards"},
                    {"@type": "ListItem", "position": 3, "name": "The Slab Rail", "item": url},
                ],
            },
            {
                "@type": "ItemList",
                "@id": list_id,
                "name": "PSA graded slabs on the rail",
                "url": url,
                "numberOfItems": len(items),
                "itemListElement": [
                    {"@type": "ListItem", "position": i + 1,
                     "url": f"{SITE}/products/{p['slug']}", "name": p["name"]}
                    for i, p in enumerate(items)
                ],
            },
            {
                "@type": "FAQPage",
                "@id": faq_id,
                "url": url,
                "isPartOf": {"@id": page_id},
                "mainEntity": [
                    {"@type": "Question", "name": q,
                     "acceptedAnswer": {"@type": "Answer", "text": a}}
                    for q, a in faqs
                ],
            },
        ],
    }
    dump = json.dumps(graph, indent=2, ensure_ascii=False).replace("\n", "\n  ")
    return '  <script type="application/ld+json">\n  %s\n  </script>' % dump


def rail_door(products):
    """The bright doorway to /slab-rail. Gone once every slab on it has sold."""
    items = rail_items(products)
    if not items:
        return ""
    imgs = "".join(f'<img src="/images/slab-rail/{i}-slab.webp" alt="" width="454" height="874" loading="lazy">'
                   for i, _, _ in items)
    return f'''  <section class="rail-door-section" style="padding:2.5rem 0;" aria-label="The slab rail">
    <div class="container">
      {RAIL_STYLE}
      <a class="rail-door" href="/slab-rail">
        <div class="rail-door__text">
          <h2 class="rail-door__title">THE SLAB RAIL</h2>
          <p>Our graded slabs, hanging up. Open one, turn it over and check the back.</p>
          <span class="rail-door__go">See them on the rail</span>
        </div>
        <div class="rail-door__slabs" aria-hidden="true">{imgs}</div>
      </a>
    </div>
  </section>
'''


HERO_RAIL_STYLE = """<style>
/* Desktop: the rail runs under the menu, in the space the hero already had. Nothing else moves. */
.hero-rail { --w: 113px; position: absolute; top: -40px; left: 50%; width: 100vw; margin-left: -50vw; pointer-events: none; }
.hero-rail__bar { position: absolute; left: 0; right: 0; top: 5px; height: 9px; overflow: hidden; background: linear-gradient(#8a5a12, #f6d87c 32%, #c98f2c 62%, #5e3a08); box-shadow: 0 10px 22px rgba(224, 92, 42, .28); transform-origin: 100% 50%; animation: railBar .9s cubic-bezier(.2, .8, .2, 1) .25s both; }
.hero-rail__bar::after { content: ""; position: absolute; top: 0; bottom: 0; left: 0; width: 26%; background: linear-gradient(90deg, transparent, rgba(255, 250, 225, .85), transparent); transform: translateX(-110%); animation: railGlint 7s ease-in-out 2.4s infinite; }
.hero-rail__row { position: relative; display: flex; justify-content: flex-end; gap: 8px; padding: 0 max(20px, calc((100vw - 1392px) / 2)) 0 0; }
.hero-rail__slab { flex: 0 0 var(--w); display: block; position: relative; aspect-ratio: 300 / 578; pointer-events: auto; text-decoration: none; animation: railIn 1.35s cubic-bezier(.14, .82, .26, 1) calc(.5s + var(--i) * .075s) both; }
.hero-rail__swing { display: block; position: relative; height: 100%; transform-origin: 50% 2%; will-change: transform; }
.hero-rail__slab img { display: block; width: 100%; height: 100%; filter: drop-shadow(0 12px 14px rgba(0, 0, 0, .55)) drop-shadow(0 0 16px rgba(224, 92, 42, .3)); transition: filter .25s; }
.hero-rail__slab:hover img, .hero-rail__slab:focus-visible img { filter: drop-shadow(0 12px 14px rgba(0, 0, 0, .55)) drop-shadow(0 0 26px rgba(255, 150, 95, .85)); }
.hero-rail__slab:focus-visible { outline: 3px solid #fff; outline-offset: 3px; border-radius: 8px; }
.hero-rail__shine { position: absolute; inset: 15% 1% 1%; overflow: hidden; border-radius: 6%/4%; pointer-events: none; }
.hero-rail__shine i { position: absolute; top: -5%; bottom: -5%; left: 26%; width: 34%; background: linear-gradient(90deg, transparent, rgba(255, 255, 255, .3), transparent); transform: skewX(-18deg); }
/* the paper tag that says what this is */
.hero-rail__tag { flex-basis: 106px; margin: 0 -4px; }
.hero-rail__tag .hero-rail__swing { height: auto; padding: 44px 4px 4px; }   /* the clear edge keeps the tilted paper smooth in Safari */
.hero-rail__tag .hero-rail__swing::before { content: ""; position: absolute; left: 50%; top: 0; width: 16px; height: 58px; margin-left: -8px; border: 2px solid #e7bd58; border-radius: 9px; }
.hero-rail__paper { position: relative; display: block; padding: 24px 10px 13px; text-align: center; color: #17110d; background: radial-gradient(circle at 50% 12px, transparent 4.5px, #f7ead3 5px); clip-path: polygon(20% 0, 80% 0, 100% 17%, 100% 100%, 0 100%, 0 17%); transition: filter .2s; }
.hero-rail__tag:hover .hero-rail__paper { filter: brightness(1.08); }
.hero-rail__paper b { display: block; font-family: var(--font-display); font-weight: 400; font-size: 29px; line-height: .9; letter-spacing: .01em; }
.hero-rail__paper span { display: block; margin-top: 7px; font-size: 14px; line-height: 1.25; font-weight: 700; color: #a8380f; }
/* the fan's empty corners must not swallow clicks meant for the rail */
.hero__stage, .hero__fan { pointer-events: none; }
.hero__stage .hero-card { pointer-events: auto; }
.touch-bloom { mix-blend-mode: normal; }   /* same fix as css/style.css, for phones still holding the old stylesheet */
@keyframes railBar { from { transform: scaleX(0); } to { transform: none; } }
@keyframes railGlint { 0%, 45% { transform: translateX(-110%); } 100% { transform: translateX(400%); } }
@keyframes railIn { from { transform: translateX(105vw); } to { transform: none; } }
/* fewer slabs as the window narrows, so the tag never touches the words */
@media (max-width: 1409px) { .hero-rail { --w: 100px; } }
@media (min-width: 961px) and (max-width: 1269px) { .hero-rail__slab:nth-child(n+7) { display: none; } }
@media (min-width: 961px) and (max-width: 1129px) { .hero-rail { --w: 92px; } .hero-rail__slab:nth-child(n+6) { display: none; } }
@media (min-width: 961px) and (max-width: 1010px) { .hero-rail__slab:nth-child(n+5) { display: none; } }
/* Phones and tablets: its own strip between the words and the fan. Swipe it. */
@media (max-width: 960px) {
  /* Keeps iPhone Safari from re-stacking the hero as a swipe starts, which made it drop the swipe. */
  .hero__copy, .hero-rail { will-change: transform; }
  .hero-rail { --w: 112px; position: relative; top: auto; left: auto; width: auto; min-width: 0; margin: 14px -24px -66px; pointer-events: auto; }
  .hero-rail__row { justify-content: flex-start; justify-content: safe center; padding: 0 20px 30px; overflow-x: auto; overflow-y: hidden; scrollbar-width: none; -webkit-overflow-scrolling: touch; }
  .hero-rail__row::-webkit-scrollbar { display: none; }
}
@media (prefers-reduced-motion: reduce) { .hero-rail__bar, .hero-rail__bar::after, .hero-rail__slab { animation: none; } }
</style>"""


def hero_rail(products, fan):
    """The brass rail across the top of the homepage hero. Sold slabs drop off it; no slabs, no rail.
    A slab already standing in the fan hangs last, so the same card isn't shown twice side by side."""
    shown = {p["slug"] for p in fan}
    items = sorted(rail_items(products), key=lambda r: r[1] in shown)
    if not items:
        return ""
    slabs = "".join(
        f'''
          <a class="hero-rail__slab" style="--i:{k}" href="/slab-rail#{i}" aria-label="{html.escape(n, quote=True)}, on the slab rail"><span class="hero-rail__swing"><img src="/images/slab-rail/{i}-hang.webp" alt="" width="300" height="578" fetchpriority="low" draggable="false"><span class="hero-rail__shine"><i></i></span></span></a>'''
        for k, (i, _, n) in enumerate(items, 1))
    return f'''      {HERO_RAIL_STYLE}
      <div class="hero-rail" data-hero-rail role="group" aria-label="The slab rail">
        <span class="hero-rail__bar"></span>
        <div class="hero-rail__row">
          <a class="hero-rail__slab hero-rail__tag" style="--i:0" href="/slab-rail"><span class="hero-rail__swing"><span class="hero-rail__paper"><b>The Slab Rail</b><span>Open one</span></span></span></a>{slabs}
        </div>
      </div>
      <script src="/js/hero-rail.js" defer></script>
'''


def featured_block(products, live):
    picks = [products[s] for s in FEATURED if s in products and in_stock(products[s])]
    for p in live:                      # top up if something on the list has sold
        if len(picks) >= FEATURED_COUNT:
            break
        if p not in picks and thumb(p):
            picks.append(p)
    picks = picks[:FEATURED_COUNT]
    shorts = bpp._content().PRODUCT_SHORTS

    def with_badge(p):
        c = card(p)
        if p["slug"] in shorts:
            c = c.replace('<div class="product-card__image">',
                          '<div class="product-card__image">\n'
                          f'            <a class="short-badge" href="/products/{p["slug"]}">&#9654; Seen in our Short</a>', 1)
        return c
    return f'''  <!-- GENERATED by build-site.py. These cards are copies: change the product
       in shop.html (or the FEATURED list in build-site.py) and re-run. -->
  <section class="products-section section-reveal" id="featured">
    <div class="container">
      <div class="section-header">
        <span class="section-label">FROM THE CASE</span>
        <h2 class="section-title title-underline">FEATURED <span class="gradient-text">PIECES</span></h2>
        <p class="section-desc">A few of the {len(live)} pieces in stock right now.</p>
      </div>
      <div class="products-grid products-grid--featured">
{"".join(with_badge(p) + chr(10) for p in picks)}      </div>
      <p class="section-cta"><a href="/shop" class="btn btn--primary btn--lg">Shop all {len(live)} pieces &rarr;</a></p>
    </div>
  </section>''', picks


def category_tiles(members, live):
    used, tiles = set(), []
    for cat in CATEGORIES:
        items = members[cat["slug"]]
        if not items:
            continue
        # most valuable piece not already fronting another tile
        ranked = sorted((p for p in items if thumb(p)), key=lambda p: -bpp.worth(p))
        # "face" pins a tile's picture: slabs carry no figure to rank by
        ranked.sort(key=lambda p: p["slug"] != cat.get("face"))
        face = next((p for p in ranked if p["slug"] not in used), ranked[0] if ranked else None)
        if not face:
            continue
        used.add(face["slug"])
        tiles.append(f'''        <a class="cat-tile" href="/{cat["slug"]}">
          <img class="cat-tile__img" src="{thumb(face)}" alt="{html.escape(face.get("alt") or plain(face["name"]), quote=True)}" width="390" height="390" loading="lazy">
          <span class="cat-tile__body">
            <span class="cat-tile__name">{html.escape(cat["tile"])}</span>
            <span class="cat-tile__count">{len(items)} in stock</span>
          </span>
        </a>''')
    # An "everything" tile squares the grid off and gives the shop page a door.
    rest = sorted((p for p in live if thumb(p) and p["slug"] not in used), key=lambda p: -bpp.worth(p))
    if rest:
        tiles.append(f'''        <a class="cat-tile cat-tile--all" href="/shop">
          <img class="cat-tile__img" src="{thumb(rest[0])}" alt="{html.escape(rest[0].get("alt") or plain(rest[0]["name"]), quote=True)}" width="390" height="390" loading="lazy">
          <span class="cat-tile__body">
            <span class="cat-tile__name">Everything</span>
            <span class="cat-tile__count">{len(live)} in stock</span>
          </span>
        </a>''')
    return f'''  <!-- GENERATED by build-site.py from the CATEGORIES list. -->
  <section class="cat-section section-reveal" id="categories">
    <div class="container">
      <div class="section-header">
        <span class="section-label">BROWSE THE CASE</span>
        <h2 class="section-title title-underline">SHOP BY <span class="gradient-text">CATEGORY</span></h2>
      </div>
      <div class="cat-tiles">
{chr(10).join(tiles)}
      </div>
    </div>
  </section>'''


def hero_cards(products, live):
    """Three real cards for the homepage hero fan: the first FEATURED pieces
    that are in stock and have a cut-out at images/hero/<slug>.webp. To add
    one, cut the card out of its photo (transparent background, about 760px
    tall) and save it under that name, then make the three lighter copies the
    page really loads:
      cwebp -q 78 -m 6 -sharp_yuv X.webp -o X-760.webp
      cwebp -q 78 -m 6 -sharp_yuv -resize 0 520 X.webp -o X-520.webp
      cwebp -q 0 -alpha_q 70 -resize 0 380 X.webp -o X-mask.webp   (outline only)
    Without the copies the page falls back to the full file."""
    order = [products[s] for s in FEATURED if s in products] + live
    picks = []
    for p in order:
        if in_stock(p) and p not in picks and os.path.exists(
                os.path.join(REPO, "images", "hero", p["slug"] + ".webp")):
            picks.append(p)
        if len(picks) == 3:
            break
    if len(picks) < 3:
        return "          <!-- fewer than three in-stock pieces have a cut-out in images/hero/ -->", []
    out = []
    # centre card first in the list, but painted last so it sits on top
    for pos, p in (("l", picks[1]), ("r", picks[2]), ("c", picks[0])):
        src = f"/images/hero/{p['slug']}.webp"
        dims = ""
        try:
            from PIL import Image
            w, h = Image.open(os.path.join(REPO, src.lstrip("/"))).size
            dims = f' width="{w}" height="{h}"'
        except Exception:
            pass
        mask, srcset = src, ""
        small = [src.replace(".webp", s + ".webp") for s in ("-520", "-760", "-mask")]
        if dims and all(os.path.exists(os.path.join(REPO, f.lstrip("/"))) for f in small):
            # sizes: the card's share of .hero__stage's height (style.css), times its shape
            share = (0.66, 0.71) if pos == "c" else (0.54, 0.56)
            k, d = share[0] * w / h, share[1] * w / h
            mask, src = small[2], small[1]
            srcset = (f' srcset="{small[0]} {round(520 * w / h)}w, {small[1]} {w}w"'
                      f' sizes="(max-width: 960px) min({96 * k:.0f}vw, {470 * k:.0f}px),'
                      f' clamp({400 * d:.0f}px, {41 * d:.0f}vw, {560 * d:.0f}px)"')
        name = html.escape(plain(p["title"]), quote=True)
        prio = ' fetchpriority="high"' if pos == "c" else ""
        out.append(f'''          <a class="hero-card hero-card--{pos}" href="/products/{p["slug"]}" aria-label="{name}">
            <span class="hero-card__float" style="--mask:url({mask})">
              <img src="{src}"{srcset} alt="{name}"{dims} loading="eager"{prio}>
            </span>
          </a>''')
    return "\n".join(out), picks


def shorts_block():
    """Homepage "From the table" row (site_content.py SHORTS)."""
    sc = bpp._content()
    figs = "\n".join(bpp.short_figure(v, t) for v, t in sc.SHORTS)
    return f'''  <!-- GENERATED by build-site.py from SHORTS in site_content.py. -->
  <section class="shorts-section section-reveal" id="videos" aria-labelledby="shortsTitle">
    <div class="container">
      <div class="section-header">
        <span class="section-label">VIDEOS</span>
        <h2 class="section-title title-underline" id="shortsTitle">From the <span class="gradient-text">table</span></h2>
        <p class="section-desc">What actually happens at the table. Deals, pulls and the odd tyre kicker.</p>
      </div>
      <div class="shorts-row shorts-row--scroll">
{figs}
      </div>
      <p class="shorts-more">More on <a href="{sc.YOUTUBE}" target="_blank" rel="noopener">YouTube</a> / <a href="{sc.TIKTOK}" target="_blank" rel="noopener">TikTok</a> / <a href="{sc.INSTAGRAM}" target="_blank" rel="noopener">Instagram</a></p>
    </div>
  </section>'''


VIDEOS_PAGE = """<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <!-- GENERATED by build-site.py from SHORTS / PRODUCT_SHORTS in site_content.py.
       Do not edit: change site_content.py, then re-run. -->
  <title>Videos from the Table | High End Fire</title>
  <meta name="description" content="Shorts from the High End Fire table at Adelaide card shows: deals, big pulls and the cards we sell. Buy the cards you see in them.">
  <link rel="canonical" href="{site}/videos">
  <meta name="robots" content="index, follow">
  <meta name="theme-color" content="#e05c2a">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="High End Fire Collectables">
  <meta property="og:title" content="Videos from the Table | High End Fire">
  <meta property="og:url" content="{site}/videos">
  <meta property="og:image" content="{site}/images/jonathon-vendor-table.jpg">
  <meta name="twitter:card" content="summary_large_image">

{fonts_head}
  <link rel="stylesheet" href="/css/style.css">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="/images/favicon-16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/images/favicon-180.png">
  <link rel="manifest" href="/manifest.json">

  <script type="application/ld+json">
  {ld}
  </script>
  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="/js/source-tracking.js"></script>
</head>
<body class="page-videos">
  {header}

  <main>
  <section class="shorts-section videos-page">
    <div class="container">
      <div class="section-header">
        <span class="section-label">VIDEOS</span>
        <h1 class="section-title title-underline revealed">From the <span class="gradient-text">table</span></h1>
        <p class="section-desc">Shorts from our table at the shows. Where a card in the video is for sale, the link under it takes you straight there.</p>
      </div>
      <div class="shorts-row">
{figs}
      </div>
      <p class="shorts-more">More on <a href="{youtube}" target="_blank" rel="noopener">YouTube</a> / <a href="{tiktok}" target="_blank" rel="noopener">TikTok</a> / <a href="{instagram}" target="_blank" rel="noopener">Instagram</a></p>
    </div>
  </section>

{firstdibs}
  </main>

  {footer}

  <script src="/js/cart.js"></script>
  <script src="/js/main.js"></script>
  <script src="/js/watchlist.js" defer></script>
</body>
</html>
"""


def videos_page(products, header, footer):
    sc = bpp._content()
    # each Short links to the first in-stock card it features
    buy = {}
    for slug, ids in sc.PRODUCT_SHORTS.items():
        if slug in products and in_stock(products[slug]):
            for v in ids:
                buy.setdefault(v, slug)
    allv = sc.SHORTS + [s for s in sc.SHORTS_EXTRA if s[0] not in dict(sc.SHORTS)]
    figs = "\n".join(bpp.short_figure(v, t, buy.get(v)) for v, t in allv)
    ld = {"@context": "https://schema.org", "@type": "ItemList", "name": "Videos from the table",
          "url": SITE + "/videos",
          "itemListElement": [{"@type": "ListItem", "position": i + 1,
                               "url": f"https://www.youtube.com/shorts/{v}", "name": t}
                              for i, (v, t) in enumerate(allv)]}
    return VIDEOS_PAGE.format(
        fonts_head=bpp.FONTS_HEAD,
        site=SITE, header=header, footer=footer, figs=figs,
        ld=json.dumps(ld, indent=2, ensure_ascii=False).replace("\n", "\n  "),
        youtube=sc.YOUTUBE, tiktok=sc.TIKTOK, instagram=sc.INSTAGRAM,
        firstdibs=bpp.firstdibs_block("firstdibs-videos")).replace(
            'href="/videos" class="nav__link"', 'href="/videos" class="nav__link" aria-current="page"')


def legacy_links(products):
    """The homepage used to hold every product as /#slug and every section as
    /#pokemon. Send those old links to the page that now holds the thing."""
    return ('''  <!-- GENERATED by build-site.py. Old /#section and /#product links. -->
  <script>
  (function () {
    var sections = %s;
    var products = %s;
    function go() {
      var h = location.hash.slice(1);
      if (!h || document.getElementById(h)) return;
      if (sections[h]) location.replace(sections[h]);
      else if (products.indexOf(h) > -1) location.replace('/products/' + h);
    }
    go();
    window.addEventListener('hashchange', go);
  })();
  </script>''' % (json.dumps(LEGACY_ANCHORS), json.dumps(sorted(products))))


# ---------------------------------------------------------------------------
# other pages
# ---------------------------------------------------------------------------

def sync_nav(header):
    """Give the hand-written pages the same menu links as the master header,
    and repoint any stale homepage-section links in them."""
    links = re.search(r'<nav class="nav"[^>]*>(.*?)</nav>', header, re.S).group(1)
    changed = []
    for rel in NAV_SYNC:
        path = os.path.join(REPO, rel)
        if not os.path.exists(path):
            continue
        s = read(rel)
        m = re.search(r'(<nav class="nav"[^>]*>)(.*?)(</nav>)', s, re.S)
        new = s
        if m:
            mine = links
            page = "/" + rel[:-5] if not rel.endswith("index.html") else "/" + rel[:-11]
            mine = mine.replace(f'href="{page}" class="nav__link"',
                                f'href="{page}" class="nav__link" aria-current="page"')
            new = s[:m.start(2)] + mine + s[m.end(2):]
        for anchor, dest in LEGACY_ANCHORS.items():
            if anchor == "reviews":
                continue
            new = new.replace(f'href="/#{anchor}"', f'href="{dest}"')
        if new != s:
            write(rel, new)
            changed.append(rel)
    return changed


def sync_chrome(header, footer):
    """Contact bar, First dibs signup and footer on the hand-written pages.
    Each goes in a BUILD region, added the first time this runs."""
    topbar = re.search(r'<!-- BUILD:topbar -->\n(.*?)[ \t]*<!-- /BUILD:topbar -->', header, re.S).group(1)
    changed = []
    for rel, tag in CHROME_SYNC.items():
        if not os.path.exists(os.path.join(REPO, rel)):
            continue
        s = new = read(rel)
        # contact bar: first thing inside the page's own header
        if "<!-- BUILD:topbar -->" not in new:
            new = re.sub(r'(<header class="header">\n)',
                         r'\1    <!-- BUILD:topbar -->\n    <!-- /BUILD:topbar -->\n', new, count=1)
        new = region(new, "topbar", topbar, rel)
        # footer: the master copy, replacing whatever the page had
        if "<!-- BUILD:footer -->" not in new:
            m = re.search(r'[ \t]*<footer\b.*?</footer>\n?', new, re.S)
            mark = "  <!-- BUILD:footer -->\n  <!-- /BUILD:footer -->\n"
            if m:
                new = new[:m.start()] + mark + new[m.end():]
            else:
                i = new.index("</main>") + len("</main>\n") if "</main>" in new else new.index("</body>")
                new = new[:i] + "\n" + mark + new[i:]
        new = region(new, "footer", "  " + footer, rel)
        # First dibs: just above the footer
        if "<!-- BUILD:firstdibs -->" not in new:
            new = new.replace("  <!-- BUILD:footer -->",
                              "  <!-- BUILD:firstdibs -->\n  <!-- /BUILD:firstdibs -->\n\n  <!-- BUILD:footer -->", 1)
        new = region(new, "firstdibs", bpp.firstdibs_block("firstdibs-" + tag), rel)
        # the scripts the signup and the menu need
        for js in ("main.js", "watchlist.js"):
            if not re.search(r'src="/?js/%s"' % js, new):
                new = new.replace("</body>", f'  <script src="/js/{js}" defer></script>\n</body>', 1)
        if new != s:
            write(rel, new)
            changed.append(rel)
    return changed


def sync_sitemap(cats):
    s = read("sitemap.xml")
    today = datetime.date.today().isoformat()
    rail_pics = "".join(f"    <image:image>\n      <image:loc>{SITE}/images/slab-rail/{n}.{ext}</image:loc>\n    </image:image>\n"
                        for n, ext in [("share-rail", "jpg")] + [(f"{i}-slab", "webp") for i, _, _ in RAIL])
    rows = "".join(
        f"  <url>\n    <loc>{SITE}/{slug}</loc>\n    <lastmod>{today}</lastmod>\n"
        f"    <changefreq>daily</changefreq>\n    <priority>{prio}</priority>\n{rail_pics if slug == 'slab-rail' else ''}  </url>\n"
        for slug, prio in [("shop", "0.9")] + [(c["slug"], "0.8") for c in cats]
        + [("slab-rail", "0.6"), ("sold", "0.4"), ("videos", "0.5")])
    block = "  <!-- BUILD:categories -->\n" + rows + "  <!-- /BUILD:categories -->\n"
    if "<!-- BUILD:categories -->" in s:
        old = re.search(r'  <!-- BUILD:categories -->\n(.*?)  <!-- /BUILD:categories -->\n', s, re.S)
        # keep the old lastmod when nothing but the date would change
        strip = lambda t: re.sub(r"<lastmod>[^<]*</lastmod>", "", t)
        if strip(old.group(1)) == strip(rows):
            return False
        s = s[:old.start()] + block + s[old.end():]
    else:
        i = s.index("  <url>", s.index("</url>"))      # straight after the homepage row
        s = s[:i] + block + s[i:]
    write("sitemap.xml", s)
    return True


# ---------------------------------------------------------------------------

def build():
    src = bpp.load_catalogue()
    products = bpp.parse_products(src)
    if len(products) < 10:
        sys.exit("!! Found fewer than 10 products in shop.html. The card markup "
                 "has probably changed shape. Nothing written.")
    header, footer = bpp.load_chrome()

    live = [p for p in products.values() if in_stock(p)]
    sold = [p for p in products.values() if not in_stock(p)]
    members = {c["slug"]: [p for p in live if c["match"](p)] for c in CATEGORIES}
    counts = {slug: len(items) for slug, items in members.items()}
    counts.update(shop=len(live), sold=len(sold))
    cats = [c for c in CATEGORIES if members[c["slug"]]]

    untagged = [p["slug"] for p in products.values() if 'data-tags="' not in p["block"]]
    if untagged:
        print("  ! no data-tags attribute (add one, even if empty): " + ", ".join(untagged))

    # shop.html — the catalogue page itself
    shop = src
    shop = region(shop, "header", "  " + header, "shop.html")
    shop = region(shop, "footer", "  " + footer, "shop.html")
    shop = region(shop, "filterbar", filterbar("shop", counts), "shop.html")
    shop = region(shop, "ld", list_ld("Shop", "/shop", [("Home", "/"), ("Shop", "/shop")], live), "shop.html")
    shop = region(shop, "faq", faq_block("shop") + faq_ld_script("shop"), "shop.html")
    shop = region(shop, "firstdibs", bpp.firstdibs_block("firstdibs-shop"), "shop.html")
    write("shop.html", shop)

    # category pages + sold archive
    for c in cats:
        write(c["slug"] + ".html", category_page(c, members[c["slug"]], counts, header, footer))
        print(f"  ✓ /{c['slug']:26s} {len(members[c['slug']])} in stock")
    for c in CATEGORIES:
        if c not in cats and os.path.exists(os.path.join(REPO, c["slug"] + ".html")):
            print(f"  ! /{c['slug']} is now empty; its page was left as it was. Delete or restock.")
    write("sold.html", category_page(SOLD, sold, counts, header, footer))
    print(f"  ✓ /{'sold':26s} {len(sold)} sold")

    # homepage
    idx = read("index.html")
    feat, picks = featured_block(products, live)
    idx = region(idx, "featured", feat, "index.html")
    idx = region(idx, "categories", category_tiles(members, live), "index.html")
    idx = region(idx, "legacy-links", legacy_links(products), "index.html")
    fan, fan_picks = hero_cards(products, live)
    idx = region(idx, "hero-cards", fan, "index.html")
    idx = region(idx, "hero-rail", hero_rail(products, fan_picks), "index.html")
    idx = region(idx, "shorts", shorts_block(), "index.html")
    idx = region(idx, "rail-door", rail_door(products), "index.html")
    write("index.html", idx)
    print(f"  ✓ homepage: {len(picks)} featured, {len(cats)} category tiles, "
          f"hero fan: {', '.join(p['slug'] for p in fan_picks) or 'none'}")

    rail = read("slab-rail.html")
    for name, content in (("rail-list", rail_list(products)), ("rail-ld", rail_ld(products)), ("rail-footer", "  " + footer)):
        rail = region(rail, name, content, "slab-rail.html")
    write("slab-rail.html", rail)
    print(f"  ✓ /slab-rail: {len(rail_items(products))} slabs on the rail")

    write("videos.html", videos_page(products, header, footer))
    print("  ✓ /videos")

    changed = sync_nav(header)
    if changed:
        print("  ✓ menu updated on: " + ", ".join(changed))
    changed = sync_chrome(header, footer)
    if changed:
        print("  ✓ contact bar, First dibs and footer updated on: " + ", ".join(changed))
    if sync_sitemap(cats):
        print("  ✓ sitemap.xml: shop + category URLs")

    print()
    bpp.build()
    print(f"\nDone. {len(live)} in stock, {len(sold)} sold, {len(products)} product pages.")


if __name__ == "__main__":
    build()
