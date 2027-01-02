#!/usr/bin/env python3
"""Generate one landing page per product, at /products/<slug>.

Google Merchant Center requires each product in the feed to have its own
landing page. Every product on this site lives as an anchor on index.html,
and Google strips URL fragments when crawling, so a feed built on /#slug
would look like 64 products sharing one page and get disapproved as a
generic landing page.

These pages reuse the site's own header, footer, CSS and scripts. cart.js
finds products with `.product-card[data-product-id]` on DOM ready, so a page
carrying one product card gets a working Add to Cart with no JS changes.

Run from the repo root:  python3 build-product-pages.py
"""
import json, os, re, sys, html
from card_facts import CARD_FACTS

REPO = os.path.dirname(os.path.abspath(__file__))
SITE = "https://highendfire.com.au"

# Our own copies of the two site fonts (Open Font License, licence text in
# fonts/). Every generated page uses this block, and the hand-written pages
# carry the same lines. Latin letters only; weights 300 to 900.
FONTS_HEAD = """  <link rel="preload" href="/fonts/dm-sans-v17-latin.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="/fonts/bebas-neue-v16-latin.woff2" as="font" type="font/woff2" crossorigin>
  <style>
    @font-face { font-family: 'Bebas Neue'; font-weight: 400; font-display: swap; src: url(/fonts/bebas-neue-v16-latin.woff2) format('woff2'); }
    @font-face { font-family: 'DM Sans'; font-weight: 300 900; font-display: swap; src: url(/fonts/dm-sans-v17-latin.woff2) format('woff2'); }
    @font-face { font-family: 'DM Sans'; font-style: italic; font-weight: 300 900; font-display: swap; src: url(/fonts/dm-sans-v17-latin-italic.woff2) format('woff2'); }
  </style>"""
OUTDIR = os.path.join(REPO, "products")

BRAND_BY_SECTION = {
    "pokemon": "Pokemon",
    "dragonball": "Dragon Ball Super Card Game",
    "onepiece": "One Piece Card Game",
    "retro": "Retro Gaming",
}

# Every product gets its own page — that is pure SEO upside and costs nothing.
# The Merchant Center FEED is a separate, narrower question: see SEALED_PRODUCTS.
ONLY_PILOT = False

# Sealed product, listed explicitly rather than pattern-matched on the name.
# Matching on words like "box" or "booster" is not safe: it catches the PSA 9
# "Gold Star ... Gift Box" single and the "Precious Collector Box" promo CARD,
# both of which are graded/condition-listed singles, not sealed retail product.
# Putting either in a Shopping feed as new sealed stock would misdescribe them.
#
# Only in-stock, buyable sealed lines belong here. The One Piece Romance Dawn
# sealed box is genuinely sealed but sits above the enquiry threshold, so the
# feed builder drops it anyway.
SEALED_PRODUCTS = [
    "sv10-destined-rivals-booster-box",
    "ascended-heroes-booster-bundle",
    "pitch-black-booster-box",
    "pitch-black-etb",
    "pitch-black-booster-bundle",
    "chaos-rising-booster-bundle",
    "lost-abyss-s11-booster-box-jp",
    "25th-anniversary-collection-s8a-booster-box-jp",
    "paradigm-trigger-s12-booster-box-jp",
    "terastal-festival-ex-sv8a-booster-box-jp",
    "storm-emeralda-m6-booster-box-jp",
    "triple-beat-sv1a-booster-box-jp",
    "mega-dream-ex-m2a-booster-box-jp",
    "mega-starter-set-bundle-jp",
    "abyss-eye-m5-booster-box-jp",
    "stellar-miracle-sv7-deck-build-box-jp",
]

# Back-compat alias — build() still reads PILOT when ONLY_PILOT is on.
PILOT = SEALED_PRODUCTS


CATALOGUE = "shop.html"   # every product card is authored here (see its header comment)

# Where each catalogue section's own page lives.
SECTION_URL = {"pokemon": "/pokemon-cards", "dragonball": "/dragon-ball-cards",
               "onepiece": "/one-piece-cards"}


def load_catalogue():
    with open(os.path.join(REPO, CATALOGUE), encoding="utf-8") as f:
        return f.read()


# Older scripts (the Merchant feed builder) still call this name.
load_index = load_catalogue


def load_chrome():
    """Site header and footer. index.html holds the master copy of both."""
    with open(os.path.join(REPO, "index.html"), encoding="utf-8") as f:
        s = f.read()
    header = slice_between(s, "<header", "</header>")
    footer = slice_between(s, "<footer", "</footer>")
    fix = lambda c: fix_anchor_links(
        re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', c))
    return fix(header), fix(footer)


def slice_between(s, start, end):
    i = s.index(start)
    j = s.index(end, i) + len(end)
    return s[i:j]


def sections_in(s):
    return [(m.start(), m.group(1)) for m in
            re.finditer(r'<section class="products-section[^"]*"[^>]*id="([^"]+)"', s)]


def parse_products(s):
    out = {}
    secs = sections_in(s)
    for m in re.finditer(r'<div id="([^"]+)"[^>]*class="product-card[^"]*"[^>]*>', s):
        slug = m.group(1)
        block = re.search(
            r'( *<div id="%s".*?\n        </div>\n)' % re.escape(slug), s, re.S)
        if not block:
            continue
        b = block.group(1)
        tag = re.search(r'<div id="%s"[^>]*>' % re.escape(slug), b).group(0)

        def attr(name):
            mm = re.search(r'%s="([^"]*)"' % re.escape(name), tag)
            return mm.group(1) if mm else None

        name = attr("data-product-name")
        if not name:
            continue
        desc = re.search(r'<p class="product-card__desc">(.*?)</p>', b, re.S)
        h3 = re.search(r'<h3 class="product-card__name">(.*?)</h3>', b, re.S)
        alt = re.search(r'<img[^>]*alt="([^"]*)"', b)
        sec = [name for start, name in secs if start < m.start()]
        out[slug] = dict(
            slug=slug,
            section=sec[-1] if sec else "pokemon",
            name=name,
            title=re.sub(r"\s+", " ", h3.group(1)).strip() if h3 else name,
            desc=re.sub(r"\s+", " ", desc.group(1)).strip() if desc else "",
            price=int(attr("data-product-price") or 0),
            # Regular ("was") price, present only while an item is on sale.
            # data-product-price stays the price actually charged, because
            # api/_catalog.js reads it as the pricing authority.
            rrp=int(attr("data-product-rrp") or 0),
            stock=int(attr("data-stock") or 0),
            condition=attr("data-product-condition") or "",
            image=attr("data-product-image") or "",
            alt=alt.group(1) if alt else name,
            block=b,
            enquiry="data-enquiry-only" in tag,
            tags=(attr("data-tags") or "").split(),
            set=attr("data-set") or "",
        )
    return out


def gallery_for(slug):
    with open(os.path.join(REPO, "js", "lightbox.js"), encoding="utf-8") as f:
        js = f.read()
    m = re.search(r"'%s':\s*\[(.*?)\]" % re.escape(slug), js, re.S)
    if not m:
        return []
    # lightbox.js paths are root-relative ('/images/...'); callers build URLs as
    # SITE + '/' + path, so normalise the leading slash off here.
    return [g.lstrip("/") for g in
            re.findall(r"'/?(?:\./)?(images/products/[^']+)'", m.group(1))]


def strip_tags(t):
    return html.unescape(re.sub(r"<[^>]+>", "", t)).strip()


ENQUIRY_THRESHOLD = 3000  # mirrors js/cart.js — above this the site shows no price


def fix_anchor_links(chunk):
    """Header and footer are lifted from index.html, where '#pokemon' etc. are
    on-page anchors. On /products/<slug> those ids don't exist, so every nav
    link, the logo and Shop Now went nowhere. Point them back at the homepage."""
    chunk = re.sub(r'href="#"', 'href="/"', chunk)
    return re.sub(r'href="#([^"]+)"', r'href="/#\1"', chunk)


TITLE_LIMIT = 60


def strip_hash(name):
    """# is catalogue notation (Mew ex #232). It is noise in a search title."""
    return re.sub(r"\s+", " ", name.replace("#", "")).strip()


def nickname_body(name, aka):
    """Card name with the hash and a trailing quoted nickname removed.
    A mid-name 'Pokemon' is dropped too, so 'Mew ex #232 Pokemon Paldean
    Fates' plus AKA 'Bubble Mew' becomes 'Mew ex 232 Paldean Fates'. The
    word stays when it leads the name ('Pokemon Mega Evolution ...')."""
    clean = strip_hash(name)
    clean = re.sub(r"\s+['\"]%s['\"]$" % re.escape(aka), "", clean).strip()
    body = re.sub(r"\s+Pokemon\b", "", clean)
    return re.sub(r"\s+", " ", body).strip()


def aka_for(slug, product, sc):
    """Nickname from the AKA map, or from listing copy such as
    'The one they call Bubble Mew'. Never invents a name."""
    mapped = (getattr(sc, "AKA", {}) or {}).get(slug)
    if mapped:
        return mapped
    desc = strip_tags((product or {}).get("desc") or "")
    m = re.search(r"\bthey call ([A-Z][\w' -]{1,40}?)(?:[.,]|$)", desc)
    if not m:
        return None
    nick = m.group(1).strip()
    hay = (strip_tags((product or {}).get("name") or "") + " " + desc).lower()
    if nick.lower() not in hay:
        return None
    return nick


def search_alias_for(slug, sc):
    return (getattr(sc, "SEARCH_ALIAS", {}) or {}).get(slug)


def seo_display_name(name, aka=None, alias=None):
    """Visible product name for titles, H1, schema and image alt text."""
    clean = strip_hash(name)
    if aka:
        body = nickname_body(name, aka)
        aka_words = aka.split()
        body_words = body.split()
        if (body_words and aka_words
                and body_words[0].lower() == aka_words[-1].lower()):
            rest = " ".join(body_words[1:]).strip()
            return (aka + (" " + rest if rest else "")).strip()
        if aka.lower() in body.lower():
            return body
        return f"{aka} {body}".strip()
    if alias and alias.lower() not in clean.lower():
        stripped = re.sub(r"^[\w]+'s\s+", "", clean)
        if stripped != clean:
            return (alias + " " + re.sub(r"^" + re.escape(alias.split()[-1]) + r"\s+",
                                         "", stripped, flags=re.I)).strip()
        return f"{alias} {clean}".strip()
    return clean


def title_tag_for(name, aka=None, limit=TITLE_LIMIT, alias=None):
    """Search title. A nickname leads when the card has one, then the card,
    set and number, with no stray #. Stay near Google's ~60 character width.

    Nickname form, from the catalogue name "Mew ex #232 Pokemon Paldean Fates"
    and AKA "Bubble Mew":
    "Bubble Mew ex 232 Paldean Fates"
    """
    display = seo_display_name(name, aka, alias)
    if "pokemon" not in display.lower() and "Base Set" in display:
        display = display.replace("Base Set", "Pokemon Base Set", 1)
    if aka or alias:
        if len(display) <= limit:
            return display
        return _trim_title(display, limit)
    branded = f"{display} | High End Fire"
    if len(branded) <= limit:
        return branded
    return _fit_name(display, limit)


def image_alt_for(name, aka=None, alias=None, condition="", view=1, sold=False):
    """Descriptive alt text built only from listing data."""
    display = seo_display_name(name, aka, alias)
    if "pokemon" not in display.lower() and "Base Set" in display:
        display = display.replace("Base Set", "Pokemon Base Set", 1)
    bits = [display]
    if condition:
        bits.append(condition.replace("—", "-").replace("–", "-").title()
                    .replace("Psa", "PSA").replace("Nm", "NM").replace("Lp", "LP"))
    if view > 1:
        bits.append(f"photo {view}")
    if sold:
        bits.append("sold")
    return ", ".join(bits)


def set_img_alt(block, alt):
    return re.sub(
        r'(<img\b[^>]*\balt=")[^"]*(")',
        lambda m: m.group(1) + html.escape(alt, quote=True) + m.group(2),
        block, count=1)


def _fit_name(clean, limit):
    """Use the whole card name when it is about `limit` characters. Further
    past that, drop the longest middle word so the card stays at the front
    and the number or grade stays at the end."""
    if len(clean) <= limit + 5:
        return clean
    words = clean.split()
    while len(" ".join(words)) > limit and len(words) > 4:
        if len(words) - 2 <= 2:
            break
        drop = max(range(2, len(words) - 2), key=lambda i: len(words[i]))
        del words[drop]
    text = " ".join(words)
    if len(text) <= limit + 5:
        return text
    return _trim_title(text, limit)


def _trim_title(text, limit):
    if len(text) <= limit:
        return text
    short = text[:limit].rsplit(" ", 1)[0].rstrip(" -–—,/|")
    return short or text[:limit]


def thumb_of(p):
    m = re.search(r'<img[^>]*src="([^"]+)"', p["block"])
    return ("/" + m.group(1).lstrip("/")) if m else None


def worth(p):
    """For ordering only. A piece sold by enquiry carries no figure, so it ranks
    above everything that does."""
    return p["price"] or 10**6


def related_for(p, products, n=4):
    """In-stock pieces from the same shelf, closest in price first. Gives every
    product page real internal links instead of being a dead end."""
    pool = [q for q in products.values()
            if q["slug"] != p["slug"] and q["stock"] > 0 and thumb_of(q)]
    same = [q for q in pool if q["section"] == p["section"]]
    if len(same) < n:
        same += [q for q in pool if q not in same]
    # Sealed boxes suggest other sealed boxes, singles suggest singles.
    sealed = lambda q: q["slug"] in SEALED_PRODUCTS
    same.sort(key=lambda q: (q["section"] != p["section"], sealed(q) != sealed(p),
                             abs(worth(q) - worth(p))))
    picks = same[:n]
    if not picks:
        return ""
    tiles = []
    for q in picks:
        name = html.escape(strip_tags(q["title"]))
        priced = not q["enquiry"] and q["price"] <= ENQUIRY_THRESHOLD
        price = f'${q["price"]:,} AUD' if priced else "Enquire for price"
        alt = image_alt_for(strip_tags(q["title"]), condition=q.get("condition") or "",
                            sold=q["stock"] <= 0)
        tiles.append(
            f'          <a class="related__item" href="/products/{q["slug"]}">\n'
            f'            <img src="{thumb_of(q)}" alt="{html.escape(alt, quote=True)}" width="390" height="390" loading="lazy">\n'
            f'            <span class="related__name">{name}</span>\n'
            f'            <span class="related__price">{price}</span>\n'
            f'          </a>')
    return ('        <aside class="related" aria-labelledby="relatedTitle">\n'
            '          <h2 class="related__title" id="relatedTitle">More like this</h2>\n'
            '          <div class="related__grid">\n' + "\n".join(tiles) +
            '\n          </div>\n        </aside>\n')


# Ranking vintage product pages that should point back to the collection.
VINTAGE_COLLECTION_SLUGS = {
    "mewtwo-10-base-set",
    "gyarados-6-base-set",
    "vaporeon-12-jungle",
    "dragonite-fossil-holo",
    "mewtwo-12-delta-species-raw",
    "dragonite-149-gb-promo-jp",
}


def rail_link(p):
    """The slabs on /slab-rail can be turned over there, so say so on their own page."""
    hit = next((i for i, slug, *_ in _content().RAIL if slug == p["slug"]), None)
    if not hit:
        return ""
    return ('        <p class="product-page__vintage">Want to see the back? '
            f'<a href="/slab-rail#{hit}">Turn this slab over in 3D</a>.</p>\n')


def vintage_collection_link(p):
    """Contextual link back to the vintage collection, for ranking product pages."""
    if p["slug"] not in VINTAGE_COLLECTION_SLUGS and "vintage" not in p["tags"]:
        return ""
    return ('        <p class="product-page__vintage">Browse '
            '<a href="/vintage-pokemon-cards">more vintage Pokemon cards</a>.</p>\n')


def short_figure(vid, title, buy=None):
    """One YouTube Short as a click-to-play facade: YouTube's thumbnail and a
    play button. js/main.js swaps in the nocookie player on click."""
    t = html.escape(title, quote=True)
    out = (f'          <figure class="short">\n'
           f'            <button type="button" class="yt-facade" data-yt="{vid}" aria-label="Play: {t}">\n'
           f'              <img src="https://i.ytimg.com/vi/{vid}/hqdefault.jpg" alt="" width="480" height="360" loading="lazy">\n'
           f'              <span class="yt-facade__play" aria-hidden="true"></span>\n'
           f'            </button>\n'
           f'            <figcaption class="short__title">{t}</figcaption>\n')
    if buy:
        out += f'            <a class="short__buy" href="/products/{buy}">Buy this card &rarr;</a>\n'
    return out + '          </figure>'


def short_titles(sc):
    return dict(sc.SHORTS + sc.SHORTS_EXTRA)


def seen_on_block(slug, sc):
    ids = sc.PRODUCT_SHORTS.get(slug)
    if not ids:
        return ""
    titles = short_titles(sc)
    figs = "\n".join(short_figure(v, titles.get(v, "High End Fire on YouTube")) for v in ids)
    return ('        <section class="seen-on" aria-labelledby="seenOnTitle">\n'
            '          <h2 class="product-info__title" id="seenOnTitle">Seen on our channel</h2>\n'
            '          <div class="shorts-row shorts-row--scroll">\n' + figs +
            '\n          </div>\n'
            f'          <p class="shorts-more"><a href="{sc.YOUTUBE}" target="_blank" rel="noopener">More on YouTube</a></p>\n'
            '        </section>\n')


def firstdibs_block(source):
    """The First dibs signup. Posts to /api/subscribe through js/watchlist.js;
    `source` tags where the signup came from."""
    return f'''  <section class="watchlist-cta firstdibs" aria-labelledby="firstdibsTitle">
    <div class="container">
      <div class="watchlist-cta__card">
        <span class="section-label">EMAIL LIST</span>
        <h2 class="watchlist-cta__title" id="firstdibsTitle">First <span class="gradient-text">dibs</span></h2>
        <p class="watchlist-cta__subhead">New stock and show pickups, 24 hours before anyone else. One email when there's something worth seeing. No spam.</p>
        <form class="watchlist-form" action="/api/subscribe" method="post" novalidate data-watchlist-form>
          <input type="hidden" name="source" value="{html.escape(source, quote=True)}">
          <input type="text" name="_honey" class="watchlist-form__honey" tabindex="-1" autocomplete="off" aria-hidden="true">
          <input type="email" name="email" class="watchlist-form__input" required placeholder="you@example.com" aria-label="Email address" autocomplete="email">
          <button type="submit" class="btn btn--primary watchlist-form__submit">Get first dibs</button>
        </form>
        <p class="watchlist-cta__fineprint" data-watchlist-fineprint>Unsubscribe any time.</p>
      </div>
    </div>
  </section>'''


def buy_help(sc):
    """Who's selling and a phone number, next to the buy button."""
    return f'''            <div class="buy-help">
              <div class="sold-by">
                <img src="/images/jonathon-headshot.jpg" alt="Jonathon, who runs High End Fire" width="300" height="300" loading="lazy">
                <span class="sold-by__text"><strong>Sold by Jonathon, Adelaide</strong>Packed and posted by me.</span>
              </div>
              <p>Questions? Text <a href="tel:{sc.PHONE_TEL}">{sc.PHONE}</a></p>
            </div>
'''


def _content():
    """site_content.py holds the published copy. Loaded by path so this script
    still works when it is itself imported from build-site.py."""
    import importlib.util
    spec = importlib.util.spec_from_file_location(
        "site_content", os.path.join(REPO, "site_content.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def condition_note(p, sc):
    """Plain-English note for the listing's condition, plus the PSA cert link
    when the description quotes a certification number."""
    cond = (p["condition"] or "").upper().replace("–", "-").replace("—", "-")
    psa = re.match(r"PSA\s*(\d+)", cond)
    if not psa and "graded" in p["tags"]:      # grade only in the listing name
        psa = re.search(r"PSA\s*(\d+)", p["name"].upper())
    if psa:
        n = int(psa.group(1))
        name = sc.PSA_GRADES.get(n)
        note = (f"Graded PSA {n}" + (f" ({name})" if name else "") +
                " and sealed in its PSA case. PSA grades cards from 1 to 10.")
        cert = re.search(r"cert\.?\s*(?:no\.?|number|#)?\s*(\d{7,9})", strip_tags(p["desc"]), re.I)
        if cert:
            note += (f' Certification number {cert.group(1)}: '
                     f'<a href="https://www.psacard.com/cert/{cert.group(1)}" target="_blank" rel="noopener">'
                     'check it on PSA\'s website</a>.')
        return note, False
    if "SEALED" in cond or "sealed" in p["tags"]:
        return sc.CONDITION_NOTES["SEALED"], False
    for key in ("NM-LP", "LIGHTLY PLAYED", "NEAR MINT", "MP", "MINT"):
        if key in cond or (key == "NEAR MINT" and cond.startswith("NM")):
            return sc.CONDITION_NOTES[key], True
    return sc.CONDITION_NOTES[""], True


def store_ld():
    """Compact Store / LocalBusiness node. City only, matching the homepage."""
    return {
        "@context": "https://schema.org",
        "@type": ["Store", "LocalBusiness"],
        "@id": f"{SITE}/#store",
        "name": "High End Fire Collectables",
        "alternateName": "High End Fire",
        "url": SITE,
        "image": f"{SITE}/images/logo-dark.png",
        "telephone": "+61404311791",
        "email": "jonathon@highendfire.com.au",
        "address": {
            "@type": "PostalAddress",
            "addressLocality": "Adelaide",
            "addressRegion": "SA",
            "addressCountry": "AU",
        },
        "areaServed": [
            {"@type": "City", "name": "Adelaide"},
            {"@type": "Country", "name": "Australia"},
        ],
        "priceRange": "$$$$",
        "currenciesAccepted": "AUD",
    }


def _plain_name(p):
    return strip_tags(p.get("title") or p["name"])


def sealed_kind(p):
    n = (_plain_name(p) + " " + p["name"]).lower()
    if "elite trainer" in n or re.search(r"\betb\b", n):
        return "etb"
    if "deck build" in n:
        return "deck-build"
    if "starter" in n:
        return "starter"
    if "bundle" in n:
        return "bundle"
    if "booster box" in n or "display" in n:
        return "booster-box"
    if "sealed box" in n:
        return "sealed-box"
    return "sealed"


META_DESC_MIN = 140
META_DESC_MAX = 155
META_DESC_SHORT = 125


def meta_kind_phrase(p):
    """Short factual label for a search snippet. Uses listing tags only."""
    tags = p.get("tags") or []
    cond = (p.get("condition") or "")
    name = p.get("name") or ""
    if "sealed" in tags or "SEALED" in cond.upper():
        return "Japanese sealed product" if "japanese" in tags else "Factory sealed product"
    if "graded" in tags or re.search(r"\bPSA\s*\d+", cond + " " + name, re.I):
        return "Graded slab"
    if "complete" in name.lower() or "62/62" in name:
        return "Complete vintage set"
    if "vintage" in tags and "japanese" in tags:
        return "Japanese vintage single"
    if "vintage" in tags:
        return "Vintage WOTC single"
    if "japanese" in tags:
        return "Japanese single"
    if p.get("section") == "dragonball":
        return "Dragon Ball single"
    if p.get("section") == "onepiece":
        return "One Piece single"
    return "Collector single"


def meta_closers(p, hidden_price):
    kind = meta_kind_phrase(p)
    if p["stock"] <= 0:
        return [
            f"{kind}. This listing has sold. Browse available cards from High End Fire in Adelaide.",
            "This listing has sold. Browse other photographed cards from High End Fire in Adelaide.",
            "This listing has sold. Browse available cards from High End Fire in Adelaide.",
        ]
    if hidden_price:
        return [
            f"{kind}. Ask Jonathon for photos, condition notes and delivery options.",
            "Ask Jonathon for photos, condition details and delivery options.",
            "Ask Jonathon for photos and delivery options.",
            "Sold by enquiry from High End Fire in Adelaide.",
        ]
    return [
        f"{kind} photographed in Adelaide. $10 tracked shipping Australia-wide.",
        f"{kind} from High End Fire in Adelaide. $10 tracked shipping Australia-wide.",
        "Photographed in Adelaide. $10 tracked shipping Australia-wide.",
        "Photographed in Adelaide, with tracked shipping Australia-wide.",
        "$10 tracked shipping Australia-wide from Adelaide.",
        "Photographed in Adelaide, $10 tracked shipping.",
    ]


def fit_meta_description(text):
    text = re.sub(r"\s+", " ", (text or "")).strip()
    if len(text) <= META_DESC_MAX:
        return text
    cut = text[:META_DESC_MAX].rsplit(" ", 1)[0].rstrip(" ,;:.-")
    if cut[-1:] not in ".!?":
        cut += "."
    return cut


def product_meta_description(slug, p, desc_name, current, hidden_price, sc):
    """Keep snippets already long enough. Rewrite short ones to 140-155
    characters using the listing name, availability, listed price and
    Adelaide tracked shipping. No invented ratings, reviews or stock hype."""
    leads = getattr(sc, "META_LEADS", {}) or {}
    if slug not in leads and META_DESC_MIN <= len(current) <= META_DESC_MAX:
        return current
    if slug not in leads and len(current) >= META_DESC_SHORT and not hidden_price:
        return current

    name = leads.get(slug) or desc_name
    if p["stock"] <= 0:
        head = f"{name}."
        if not hidden_price and p["price"]:
            head += f" Listed at ${p['price']:,} AUD."
    elif hidden_price:
        head = f"{name}. Available by enquiry."
    else:
        head = f"{name}. In stock, ${p['price']:,} AUD."

    options = [re.sub(r"\s+", " ", (head + " " + c).strip())
               for c in meta_closers(p, hidden_price)]
    good = [t for t in options if META_DESC_MIN <= len(t) <= META_DESC_MAX]
    if good:
        return max(good, key=len)

    fitting = [t for t in options if len(t) <= META_DESC_MAX]
    text = max(fitting, key=len) if fitting else (min(options, key=len) if options else head)
    for pad in (" Photographed in Adelaide.",
                " High End Fire, Adelaide.",
                " Ships from Adelaide.",
                " Tracked shipping Australia-wide.",
                " Photos on request.",
                " See the shop.",
                " Adelaide."):
        if META_DESC_MIN <= len(text) <= META_DESC_MAX:
            return text
        if len(text) >= META_DESC_MIN:
            break
        if "Adelaide" in pad and "Adelaide" in text:
            continue
        trial = re.sub(r"\s+", " ", (text.rstrip(".") + "." + pad).strip())
        if len(trial) <= META_DESC_MAX:
            text = trial
    if META_DESC_MIN <= len(text) <= META_DESC_MAX:
        return text
    return fit_meta_description(text)


def who_suits_paragraphs(p, sc):
    """Factual buyer notes from the listing itself. No invented stock,
    ratings, pickup promises or investment claims."""
    sealed = "sealed" in p["tags"] or "SEALED" in (p["condition"] or "").upper()
    graded = "graded" in p["tags"] or bool(re.search(r"\bPSA\s*\d+", (p["condition"] or "") + " " + p["name"], re.I))
    japanese = "japanese" in p["tags"]
    vintage = "vintage" in p["tags"]
    game = {"pokemon": "Pokemon", "dragonball": "Dragon Ball Fusion World",
            "onepiece": "One Piece Card Game"}.get(p["section"], "Pokemon")
    paras = []

    if p["stock"] <= 0:
        paras.append("This listing has sold. The sold archive keeps the price it was listed at. "
                     "If you want something similar, send an enquiry and I will keep an eye out.")
        paras.append(sc.WHO_SHIPS)
        return paras

    set_bit = ""
    if p.get("set") in sc.SETS:
        set_bit = " It is from " + sc.SETS[p["set"]][0] + "."

    if sealed:
        kind = sealed_kind(p)
        lang = " Japanese" if japanese else ""
        if kind == "etb":
            paras.append("This is a factory sealed" + lang + " Elite Trainer Box." + set_bit +
                         " The listing description names what is inside. It suits someone who wants "
                         "to open packs and use the accessories that come with the box.")
        elif kind == "bundle":
            paras.append("This is a factory sealed" + lang + " booster bundle." + set_bit +
                         " It is a smaller sealed option than a full booster box. It suits a first "
                         "time buyer, a gift, or someone who wants to open a few packs.")
        elif kind == "starter":
            paras.append("This is a factory sealed" + lang + " starter set bundle." + set_bit +
                         " It suits someone who wants ready to play decks from one sealed purchase.")
        elif kind == "deck-build":
            paras.append("This is a factory sealed" + lang + " deck build box." + set_bit +
                         " It suits someone putting a deck together from one sealed purchase.")
        elif kind == "booster-box":
            paras.append("This is a factory sealed" + lang + " booster box." + set_bit +
                         " It suits someone who wants to open the packs, and it also suits someone "
                         "who wants to keep the box sealed and unopened.")
        elif kind == "sealed-box":
            paras.append("This is a factory sealed" + lang + " box." + set_bit +
                         " It suits someone who wants to open the packs, and it also suits someone "
                         "who wants to keep the box sealed and unopened.")
        else:
            paras.append("This is factory sealed" + lang + " product." + set_bit +
                         " It suits someone who wants to open it, or someone who wants to keep it sealed.")
        paras.append(sc.WHO_GIFT_SEALED)
        paras.append(sc.WHO_NO_ADVICE)
    elif graded:
        grade = re.search(r"PSA\s*(\d+)", (p["condition"] or "") + " " + p["name"], re.I)
        grade_txt = (" PSA " + grade.group(1)) if grade else ""
        paras.append("This is a" + grade_txt + " graded " + game + " card, sealed in its PSA case." +
                     set_bit + " It suits a graded card collector who wants the grade and "
                     "certification number on the label.")
        if p["enquiry"] or p["price"] > ENQUIRY_THRESHOLD:
            paras.append("This piece is sold by enquiry. Ask for more photos or a video, then "
                         "payment and delivery are arranged with you directly.")
        paras.append(sc.WHO_NO_ADVICE)
    else:
        bits = ["This is a raw " + game + " single."]
        if vintage:
            bits.append("It is a vintage card from the 1996 to 2003 era.")
        if japanese:
            bits.append("It is a Japanese printing.")
        if set_bit:
            bits.append(set_bit.strip())
        if p["condition"]:
            cond = p["condition"].replace("–", " ").replace("—", " ").replace("-", " ")
            bits.append("The listed condition is " + cond.title().replace("Nm", "NM").replace("Lp", "LP") + ".")
        bits.append("It suits a collector who wants this card in the condition shown in the photos.")
        paras.append(" ".join(bits))
        paras.append(sc.WHO_PHOTOS)
        if p["enquiry"] or p["price"] > ENQUIRY_THRESHOLD:
            paras.append("This piece is sold by enquiry. Ask for more photos or a video, then "
                         "payment and delivery are arranged with you directly.")

    paras.append(sc.WHO_SHIPS)
    return paras


def who_suits_html(p, sc):
    paras = who_suits_paragraphs(p, sc)
    body = "\n".join(f"            <p>{html.escape(t)}</p>" for t in paras)
    return ('          <div class="product-info__block product-info__block--wide">\n'
            '            <h2 class="product-info__title">Who this suits</h2>\n'
            f'{body}\n'
            '          </div>\n')


def card_facts_text(slug, aka):
    """One or two plain sentences saying what the card is, from card_facts.py."""
    c = CARD_FACTS.get(slug)
    if not c:
        return ""
    full = f"{c['name']} {c['number']}"
    if c["rarity"] == "Promo":
        kind = f"a Pokemon promo card, numbered {c['number']} in the {c['set']} series"
        full = c["name"]
    else:
        noun = c["rarity"] if c["rarity"].endswith("Rare") else c["rarity"] + " card"
        kind = f"{'an' if noun[0] in 'AEIOU' else 'a'} {noun} from Pokemon {c['set']}"
    lead = f"{aka} is the collector nickname for {full}, {kind}." if aka else f"{full} is {kind}."
    if c["released"]:
        y, m, d = c["released"].split("-")
        month = ("January February March April May June July August September October November December").split()[int(m) - 1]
        lead += f" The English set came out on {int(d)} {month} {y}."
    lead += f" The artwork is by {c['artist']}."
    m = re.match(r"(\d+)/(\d+)$", c["number"])
    if m and int(m[1]) > int(m[2]):
        lead += f" Its number, {int(m[1])}, is higher than the {int(m[2])} cards in the main set, which marks it as a secret rare."
    return lead


def card_facts_html(p, sc):
    c = CARD_FACTS.get(p["slug"])
    if not c:
        return ""
    aka = sc.AKA.get(p["slug"])
    esc = html.escape
    rows = [("Card number", c["number"]), ("Set", c["set"]), ("Rarity", c["rarity"]), ("Artist", c["artist"])]
    if c["hp"]:
        rows.append(("HP", str(c["hp"])))
    if c["type"]:
        rows.append(("Energy type", c["type"].replace("/", " and ")))
    dl = "\n".join(f'              <div class="spec__row"><dt>{k}</dt><dd>{esc(v)}</dd></div>' for k, v in rows)
    return (f'          <div class="product-info__block product-info__block--wide" id="card-facts">\n'
            f'            <h2 class="product-info__title">What is {esc(aka or (c["name"] + " " + c["number"]))}?</h2>\n'
            f'            <p>{esc(card_facts_text(p["slug"], aka))}</p>\n'
            f'            <dl class="spec">\n{dl}\n            </dl>\n'
            f'          </div>\n')


def info_block(p, sc, section_label, price_hidden):
    """Everything under the stage: details table, condition, the set, how
    buying works. Built only from the card's own data and site_content.py."""
    esc = html.escape
    sealed = "sealed" in p["tags"]
    graded = "graded" in p["tags"]
    kind = "Sealed product" if sealed else ("PSA graded single" if graded else "Raw single")
    game = {"Pokemon": "Pokemon TCG"}.get(BRAND_BY_SECTION.get(p["section"], "Pokemon"),
                                          BRAND_BY_SECTION.get(p["section"], "Pokemon"))
    rows = [("Game", game), ("Type", kind)]
    if p["condition"]:
        rows.append(("Condition", esc(p["condition"].title().replace("Psa", "PSA").replace("Nm", "NM")
                                      .replace("Lp", "LP").replace("Mp-", "MP-"))))
    if "japanese" in p["tags"]:
        rows.append(("Language", "Japanese"))
    if "vintage" in p["tags"]:
        rows.append(("Era", "Vintage (1996 to 2003)"))
    if p["stock"] > 0:
        rows.append(("Availability", "In stock" + (f" ({p['stock']} available)" if p["stock"] > 1 else " (1 available)")))
    else:
        rows.append(("Availability", "Sold"))
    if p["stock"] > 0:
        rows.append(("Price", "By enquiry" if price_hidden else f"${p['price']:,} AUD"))
    elif not price_hidden:
        rows.append(("Listed at", f"${p['price']:,} AUD"))
    rows.append(("Ships from", "Adelaide, Australia"))
    rows.append(("SKU", "HEF-" + p["slug"].upper()))
    table = "\n".join(f'              <div class="spec__row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in rows)

    note, raw = condition_note(p, sc)
    cond = f'            <p>{note}</p>\n'
    if raw:
        cond += f'            <p>{sc.RAW_FOOTNOTE}</p>\n'

    about = ""
    if p["set"] in sc.SETS:
        name, text = sc.SETS[p["set"]]
        about = (f'          <div class="product-info__block">\n'
                 f'            <h2 class="product-info__title">About {esc(name)}</h2>\n'
                 f'            <p>{esc(text)}</p>\n'
                 f'          </div>\n')
    elif p["set"]:
        print(f"  ! {p['slug']}: data-set=\"{p['set']}\" has no entry in site_content.py SETS", file=sys.stderr)

    buying = list(sc.BUYING)
    if p["stock"] > 0 and price_hidden:
        buying.insert(0, sc.BUYING_ENQUIRY)
    if sealed or graded:   # the toploader line is about raw singles, not boxes or slabs
        buying = [(k, v.split(" Singles ship")[0]) if k == "Packaging" else (k, v) for k, v in buying]
    buy = "\n".join(f'              <div class="spec__row"><dt>{k}</dt><dd>{v}</dd></div>' for k, v in buying)

    return f'''        <div class="product-info">
          <div class="product-info__block">
            <h2 class="product-info__title">Details</h2>
            <dl class="spec">
{table}
            </dl>
          </div>
          <div class="product-info__block">
            <h2 class="product-info__title">Condition</h2>
{cond}          </div>
{about}{card_facts_html(p, sc)}{who_suits_html(p, sc)}          <div class="product-info__block product-info__block--wide">
            <h2 class="product-info__title">Buying from High End Fire</h2>
            <dl class="spec">
{buy}
            </dl>
          </div>
        </div>
'''


PAGE = """<!DOCTYPE html>
<html lang="en-AU">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title_tag}</title>
  <meta name="description" content="{meta_desc}">
  <link rel="canonical" href="{url}">
  <meta name="robots" content="index, follow, max-image-preview:large">
  <meta name="theme-color" content="#e05c2a">

  <meta property="og:type" content="product">
  <meta property="og:title" content="{og_title}">
  <meta property="og:description" content="{meta_desc}">
  <meta property="og:url" content="{url}">
  <meta property="og:image" content="{site}/{image}">
  <meta property="og:site_name" content="High End Fire Collectables">
{price_meta}  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{og_title}">
  <meta name="twitter:description" content="{meta_desc}">
  <meta name="twitter:image" content="{site}/{image}">

{fonts_head}
  <link rel="stylesheet" href="/css/style.css">
  <link rel="icon" type="image/png" sizes="32x32" href="/images/favicon-32.png">
  <link rel="icon" type="image/png" sizes="16x16" href="/images/favicon-16.png">
  <link rel="apple-touch-icon" sizes="180x180" href="/images/favicon-180.png">
  <link rel="manifest" href="/manifest.json">

  <script type="application/ld+json">
  {product_ld}
  </script>
  <script type="application/ld+json">
  {crumb_ld}
  </script>
  <script type="application/ld+json">
  {store_ld}
  </script>
  <!-- Vercel Web Analytics -->
  <script defer src="/_vercel/insights/script.js"></script>
  <script defer src="/js/source-tracking.js"></script>
</head>
<body>
{header}
  <main>
    <section class="products-section product-page" id="product">
      <div class="container">
        <nav class="section-label" aria-label="Breadcrumb" style="display:block;margin-bottom:22px">
          <a href="/" style="color:inherit">Home</a> &nbsp;/&nbsp;
          <a href="{section_url}" style="color:inherit">{section_label}</a> &nbsp;/&nbsp; {title_plain}
        </nav>
        <div class="product-stage">
{block}        </div>
{gallery_btn}{gallery_photos}{info}
{seen_on}{related}{vintage_link}
        <p class="product-page__back">
          <a href="{section_url}" class="btn btn--outline btn--sm">&larr; Back to all {section_label}</a>
        </p>
      </div>
    </section>
{firstdibs}
  </main>
{footer}
  <script src="/js/cart.js" defer></script>
  <script src="/js/lightbox.js" defer></script>
  <script src="/js/main.js" defer></script>
  <script src="/js/effects.js" defer></script>
  <script src="/js/watchlist.js" defer></script>
</body>
</html>
"""


def build():
    s = load_catalogue()
    header, footer = load_chrome()
    sc = _content()

    products = parse_products(s)
    ids = {}
    id_path = os.path.join(REPO, "products-identifiers.json")
    if os.path.exists(id_path):
        ids = {k: v for k, v in json.load(open(id_path)).items()
               if not k.startswith("_") and v}

    os.makedirs(OUTDIR, exist_ok=True)
    made = []
    targets = PILOT if ONLY_PILOT else list(products.keys())
    for slug in targets:
        p = products.get(slug)
        if not p:
            print(f"  !! {slug} not found in index.html", file=sys.stderr)
            continue

        block = p["block"]
        # root-relative asset paths, and drop the homepage anchor id to avoid
        # two elements sharing an id if this page is ever embedded
        block = re.sub(r'(href|src)="(?!https?:|/|#|mailto:|tel:)', r'\1="/', block)
        # data-product-image feeds the cart drawer thumbnail; left relative it
        # resolves to /products/images/... and 404s
        block = re.sub(r'data-product-image="(?!https?:|/)', 'data-product-image="/', block)

        # The product name is this page's main heading. On the homepage it is
        # one h3 among many and links here; on its own page it is the h1 and a
        # self-link would be pointless.
        block = re.sub(
            r'<h3 class="product-card__name">\s*(?:<a [^>]*>)?(.*?)(?:</a>)?\s*</h3>',
            r'<h1 class="product-card__name">\1</h1>', block, count=1, flags=re.S)
        # The card photo is the largest thing on the page, so don't lazy-load it.
        block = re.sub(r'(<img[^>]*?) loading="lazy"',
                       r'\1 loading="eager" fetchpriority="high"', block, count=1)

        # Help and contact sit inside the card, under the price and buy button.
        tail = "          </div>\n        </div>\n"
        if block.endswith(tail):
            block = block[:-len(tail)] + buy_help(sc) + tail
        else:
            print(f"  ! {slug}: card doesn't end the usual way; no contact block added", file=sys.stderr)

        # Nickname from the listing data, used in the H1, title, meta and alt.
        aka = aka_for(slug, p, sc)
        alias = search_alias_for(slug, sc)
        title_plain = strip_tags(p["title"])
        seo_heading = seo_display_name(title_plain, aka, alias)
        block = re.sub(
            r'<h1 class="product-card__name">.*?</h1>',
            f'<h1 class="product-card__name">{html.escape(seo_heading)}</h1>',
            block, count=1, flags=re.S)
        if aka and aka.lower() not in seo_heading.lower():
            block = block.replace(
                '</h1>',
                f' <span class="product-card__aka">&lsquo;{html.escape(aka)}&rsquo;</span></h1>',
                1)

        # No photo of our own yet: the card shows a text tile, so there is no
        # gallery to open even if lightbox.js lists stock images for it.
        tile = "product-card__image--tile" in block

        imgs = gallery_for(slug) or [p["image"]]
        sold = p["stock"] <= 0
        main_alt = image_alt_for(title_plain, aka, alias, p["condition"], 1, sold)
        if not tile:
            block = set_img_alt(block, main_alt)
        seo_title = title_tag_for(title_plain, aka, alias=alias)
        if (p["section"] == "pokemon" and "pokemon" not in seo_title.lower()
                and len(seo_title) + 8 <= TITLE_LIMIT + 5):
            seo_title = seo_title.replace("Base Set", "Pokemon Base Set", 1) if "Base Set" in seo_title else seo_title
        # Description leads with the card (nickname first), not the brand
        # suffix the title adds when there is room.
        desc_name = seo_heading
        if "pokemon" not in desc_name.lower() and "Base Set" in desc_name:
            desc_name = desc_name.replace("Base Set", "Pokemon Base Set", 1)
        desc_plain = strip_tags(p["desc"])
        url = f"{SITE}/products/{slug}"

        # Price stays off enquiry-only pages (and out of their meta description
        # and Offer). The figure is deliberately not shown on the page.
        hidden_price = (p["enquiry"] or p["price"] > ENQUIRY_THRESHOLD
                        or "graded" in p["tags"]
                        or bool(re.search(r"\b(PSA|BGS|CGC)\s?\d",
                                          f'{p["name"]} {p["condition"]}', re.I)))
        if p["stock"] <= 0:
            availability = "Sold out"
            block = block.replace(">Unavailable<", ">Sold<")
        elif hidden_price:
            availability = "Available by enquiry"
        else:
            availability = "In stock"
        if hidden_price:
            if p["stock"] <= 0:
                detail = f"{availability}. Browse available cards from High End Fire, Adelaide."
            else:
                detail = f"{availability}. Ask Jonathon for photos, condition details and delivery options."
        elif p["stock"] <= 0:
            detail = (f"{availability}. ${p['price']:,} AUD. "
                      "Browse available cards from High End Fire, Adelaide.")
        else:
            cond = (p["condition"] + ". ") if p["condition"] else ""
            detail = (f"{availability}. ${p['price']:,} AUD. {cond}"
                      "$10 AU shipping; dispatch within 1 business day.")
        # Card name first (nickname-led when there is one, no stray #), then
        # price and availability. Snippets are useful up to about 158 characters.
        space = max(0, 158 - len(detail) - 2)
        short_name = desc_name if len(desc_name) <= space else desc_name[:space-1].rsplit(" ", 1)[0] + "…"
        meta_desc = short_name + ". " + detail
        meta_desc = product_meta_description(
            slug, p, desc_name, meta_desc, hidden_price, sc)

        section = p["section"]
        is_sealed = bool(re.search(r"sealed|booster|elite trainer|bundle|\bETB\b|display box",
                                   p["name"], re.I))
        kind = ("Sealed " if is_sealed else "") + {
            "pokemon": "Pokemon Cards", "dragonball": "Dragon Ball Cards",
            "onepiece": "One Piece Cards", "retro": "Retro Gaming",
        }.get(section, "Pokemon Cards")
        kind = kind.replace("Sealed Retro Gaming", "Retro Gaming")
        section_label = {"pokemon": "Pokemon", "dragonball": "Dragon Ball",
                         "onepiece": "One Piece", "retro": "Retro Gaming"}.get(
                             section, "Pokemon")

        offer = {
            "@type": "Offer",
            "url": url,
            "priceCurrency": "AUD",
            "price": str(p["price"]),
            "availability": "https://schema.org/InStock" if p["stock"] > 0
                            else "https://schema.org/SoldOut",
            # Only factory-sealed product is "new". Singles are collectibles
            # that have been owned and handled, whatever their grade.
            "itemCondition": "https://schema.org/NewCondition" if "sealed" in p["tags"]
                             else "https://schema.org/UsedCondition",
            "seller": {"@id": f"{SITE}/#store"},
            "shippingDetails": {
                "@type": "OfferShippingDetails",
                "shippingDestination": {"@type": "DefinedRegion", "addressCountry": "AU"},
                "shippingRate": {"@type": "MonetaryAmount", "value": "10", "currency": "AUD"},
                "deliveryTime": {
                    "@type": "ShippingDeliveryTime",
                    "businessDays": {"@type": "OpeningHoursSpecification", "dayOfWeek": ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday"]},
                    "handlingTime": {"@type": "QuantitativeValue", "minValue": 0, "maxValue": 1, "unitCode": "DAY"},
                    "transitTime": {"@type": "QuantitativeValue", "minValue": 3, "maxValue": 7, "unitCode": "DAY"},
                },
            },
            # No change-of-mind returns (see /refund section 4). Australian
            # Consumer Law guarantees for faulty, damaged or not-as-described
            # items still apply and cannot be excluded — those are handled
            # under /refund sections 1, 2, 3 and 5, not as a returns window.
            "hasMerchantReturnPolicy": {
                "@type": "MerchantReturnPolicy",
                "applicableCountry": "AU",
                "returnPolicyCategory": "https://schema.org/MerchantReturnNotPermitted",
            },
        }
        suits = " ".join(who_suits_paragraphs(p, sc))
        schema_desc = desc_plain
        if aka and aka.lower() not in schema_desc.lower():
            schema_desc = f"{seo_heading}. {schema_desc}".strip()
        elif seo_heading.lower() not in schema_desc.lower():
            schema_desc = f"{seo_heading}. {schema_desc}".strip()
        product_ld = {
            "@context": "https://schema.org",
            "@type": "Product",
            "name": seo_heading,
            "description": " ".join(x for x in (schema_desc, card_facts_text(slug, aka), suits) if x).strip(),
            "image": [f"{SITE}/{i}" for i in imgs],
            "brand": {"@type": "Brand", "name": BRAND_BY_SECTION.get(section, "Pokemon")},
            "category": f"{section_label} Trading Cards",
            "sku": "HEF-" + slug.upper(),
            "offers": offer,
        }
        if slug in CARD_FACTS:
            c = CARD_FACTS[slug]
            product_ld["additionalProperty"] = [
                {"@type": "PropertyValue", "name": k, "value": v}
                for k, v in (("Card number", c["number"]), ("Set", c["set"]),
                             ("Rarity", c["rarity"]), ("Artist", c["artist"]))]
        # Enquiry-only pieces show "Enquire for price" on the page. An Offer
        # with a price (or the og price tags) would hand search engines the
        # figure the page deliberately leaves out, so those pages carry neither.
        price_hidden = hidden_price
        if price_hidden:
            del product_ld["offers"]
        price_meta = "" if price_hidden else (
            f'  <meta property="product:price:amount" content="{p["price"]}">\n'
            '  <meta property="product:price:currency" content="AUD">\n')

        ident = ids.get(slug)
        if ident:
            if ident.get("gtin"):
                product_ld["gtin"] = str(ident["gtin"])
            if ident.get("mpn"):
                product_ld["mpn"] = str(ident["mpn"])

        crumb_ld = {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE},
                {"@type": "ListItem", "position": 2, "name": section_label,
                 "item": SITE + SECTION_URL.get(section, "/shop")},
                {"@type": "ListItem", "position": 3, "name": seo_heading, "item": url},
            ],
        }

        gallery_photos = ""
        if len(imgs) > 1 and not tile:
            figures = []
            for i, rel in enumerate(imgs, 1):
                alt = image_alt_for(title_plain, aka, alias, p["condition"], i, sold)
                figures.append(
                    f'          <img src="/{rel.lstrip("/")}" alt="{html.escape(alt, quote=True)}" '
                    f'width="390" height="390" loading="lazy">')
            gallery_photos = (
                '        <div class="product-photos" aria-label="Product photos">\n'
                + "\n".join(figures) + "\n        </div>\n")

        page = PAGE.format(
            fonts_head=FONTS_HEAD,
            title_tag=html.escape(seo_title),
            seen_on=seen_on_block(slug, sc),
            firstdibs=firstdibs_block("firstdibs-product-" + slug),
            related=related_for(p, products),
            vintage_link=rail_link(p) + vintage_collection_link(p),
            info=info_block(p, sc, section_label, price_hidden),
            gallery_btn=(
                '        <p class="product-stage__more"><button type="button" class="btn btn--outline btn--sm" '
                f'data-open-gallery>View all {len(imgs)} photos</button></p>\n' if len(imgs) > 1 and not tile else ""),
            gallery_photos=gallery_photos,
            og_title=html.escape(seo_title, quote=True),
            meta_desc=html.escape(meta_desc, quote=True),
            url=url, site=SITE, image=p["image"], price_meta=price_meta,
            product_ld=json.dumps(product_ld, indent=2, ensure_ascii=False).replace("\n", "\n  "),
            crumb_ld=json.dumps(crumb_ld, indent=2, ensure_ascii=False).replace("\n", "\n  "),
            store_ld=json.dumps(store_ld(), indent=2, ensure_ascii=False).replace("\n", "\n  "),
            header=header, footer=footer, block=block,
            section=section, section_label=section_label,
            section_url=SECTION_URL.get(section, "/shop"), title_plain=html.escape(seo_heading),
        )
        path = os.path.join(OUTDIR, f"{slug}.html")
        with open(path, "w", encoding="utf-8") as f:
            f.write(page)
        made.append((slug, p["price"], p["stock"], bool(ident)))
        print(f"  ✓ /products/{slug}  ${p['price']}  x{p['stock']}  id={'mpn' if ident else 'none'}")

    print(f"\n{len(made)} product pages written to {OUTDIR}")
    return made


if __name__ == "__main__":
    build()
