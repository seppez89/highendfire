"""Words that appear on generated pages. Edit here, then run build-site.py.

Kept apart from the build scripts so copy can be changed without touching
code. Everything in this file is published, so it only states things that
have been checked. If a set isn't listed in SETS, its product pages simply
don't show an "About the set" note. Don't guess to fill a gap.
"""

# ---------------------------------------------------------------------------
# "About the set" notes for product pages.
# A card opts in with  data-set="<key>"  on its block in shop.html.
# ---------------------------------------------------------------------------
SETS = {
    "base-set": ("Base Set (1999)",
        "The first English Pokemon TCG set, printed by Wizards of the Coast and released in January 1999. "
        "It has 102 cards, 16 of them holographic rares, and came in 1st Edition, Shadowless and Unlimited print runs."),
    "jungle": ("Jungle (1999)",
        "The first English expansion, released by Wizards of the Coast in June 1999. "
        "A 64-card set that brought the Eevee evolutions Vaporeon, Jolteon and Flareon into the card game."),
    "fossil": ("Fossil (1999)",
        "Wizards of the Coast's second English expansion, released in October 1999. "
        "A 62-card set whose holos include Dragonite, Gengar, Lapras and the three legendary birds."),
    "team-rocket": ("Team Rocket (2000)",
        "Released by Wizards of the Coast in April 2000. The first set built around a villain team, "
        "it introduced Dark Pokemon such as Dark Charizard and Dark Blastoise."),
    "mystery-of-the-fossils-jp": ("Mystery of the Fossils (1997, Japanese)",
        "The original Japanese release of the set English collectors know as Fossil, "
        "printed in 1997 with the old Japanese card back."),
    "ex-delta-species": ("EX Delta Species (2005)",
        "An EX-era set released in October 2005. Its Delta Species Pokemon appear as different types "
        "from usual and are marked with a δ symbol."),
    "team-up": ("Team Up (2019)",
        "A Sun & Moon set released in February 2019. It introduced Tag Team GX cards, "
        "which put two Pokemon on one card."),
    "hidden-fates": ("Hidden Fates (2019)",
        "A special Sun & Moon set released in August 2019 and sold only in boxes and tins, "
        "not in booster boxes. Best known for its Shiny Vault subset."),
    "tag-all-stars-jp": ("Tag All Stars SM12a (2019, Japanese)",
        "A Japanese high-class pack released in October 2019 that gathered the Tag Team GX cards "
        "of the Sun & Moon era into one set."),
    "dream-league-jp": ("Dream League SM11b (2019, Japanese)",
        "A Japanese Sun & Moon subset released in August 2019. Its Character Rares (CHR) "
        "show a Pokemon alongside its trainer."),
    "lost-origin": ("Lost Origin (2022)",
        "A Sword & Shield set released in September 2022, with a 30-card Trainer Gallery subset "
        "numbered TG01 to TG30."),
    "silver-tempest": ("Silver Tempest (2022)",
        "The last main Sword & Shield expansion, released in November 2022, with its own "
        "Trainer Gallery subset numbered TG01 to TG30."),
    "swsh-charizard-upc": ("Charizard Ultra-Premium Collection (2022)",
        "This Black Star Promo comes from the Sword & Shield Ultra-Premium Collection: Charizard, "
        "released in October 2022."),
    "crown-zenith": ("Crown Zenith (2023)",
        "The final Sword & Shield special set, released in January 2023. Its 70-card Galarian Gallery "
        "subset is numbered GG01 to GG70."),
    "paldea-evolved": ("Paldea Evolved (2023)",
        "The second Scarlet & Violet expansion, released in June 2023."),
    "151": ("Scarlet & Violet 151 (2023)",
        "A special set released in September 2023 covering the original 151 Pokemon in Pokedex order."),
    "paldean-fates": ("Paldean Fates (2024)",
        "A special Scarlet & Violet set released in January 2024, built around Shiny Pokemon."),
    "destined-rivals": ("Destined Rivals (2025)",
        "A Scarlet & Violet expansion released in May 2025, built around Team Rocket's Pokemon."),
    "black-bolt": ("Black Bolt (2025)",
        "Released in July 2025 alongside White Flare. Between them the two sets cover every Pokemon "
        "from the Unova region."),
    "vstar-universe-jp": ("VSTAR Universe s12a (2022, Japanese)",
        "A Japanese high-class pack released in December 2022, the closing set of the Sword & Shield era in Japan."),
    "battle-region-jp": ("Battle Region s9a (2022, Japanese)",
        "A Japanese Sword & Shield subset released in February 2022."),
    "shiny-collection-jp": ("Shiny Collection (2013, Japanese)",
        "A Japanese Black & White concept pack released in February 2013 in which every card is holofoil."),
    "lost-abyss-jp": ("Lost Abyss s11 (2022, Japanese)",
        "A Japanese Sword & Shield expansion released in July 2022, headlined by Giratina VSTAR."),
    "25th-anniversary-jp": ("25th Anniversary Collection s8a (2021, Japanese)",
        "A Japanese set released in October 2021 for the 25th anniversary of Pokemon."),
    "paradigm-trigger-jp": ("Paradigm Trigger s12 (2022, Japanese)",
        "A Japanese Sword & Shield expansion released in October 2022, headlined by Lugia VSTAR."),
    "terastal-festival-jp": ("Terastal Festival ex sv8a (2024, Japanese)",
        "A Japanese high-class pack released in December 2024, built around Eevee and its evolutions."),
    "triple-beat-jp": ("Triplet Beat sv1a (2023, Japanese)",
        "A Japanese Scarlet & Violet subset released in March 2023."),
}

# ---------------------------------------------------------------------------
# Condition notes for product pages, chosen from data-product-condition.
# ---------------------------------------------------------------------------
PSA_GRADES = {10: "Gem Mint", 9: "Mint", 8: "Near Mint-Mint", 7: "Near Mint"}

CONDITION_NOTES = {
    "SEALED": "Factory sealed and unopened.",
    "MINT": "Mint: pack-fresh, with no visible wear.",
    "NEAR MINT": "Near Mint: looks unplayed. At most a touch of edge or corner whitening that shows only on a close look.",
    "LIGHTLY PLAYED": "Lightly Played: light wear that shows on a close look, such as some edge whitening or faint surface marks.",
    "NM-LP": "Between Near Mint and Lightly Played: mostly clean, with a little wear that shows on a close look.",
    "MP": "Moderately Played: clear wear from handling, such as whitening, surface marks or soft corners.",
    "": "Raw and ungraded.",
}
RAW_FOOTNOTE = ("Every single is photographed so you can see exactly what you're getting. "
                "Want more photos or a video first? Just ask.")

# ---------------------------------------------------------------------------
# "Buying from High End Fire" on product pages. Shipping figures mirror
# api/checkout.js, which is what the customer is actually charged.
# ---------------------------------------------------------------------------
BUYING = [
    ("Shipping", "Dispatched within 1 business day of cleared payment. $10 AUD tracked Australia Post; transit is usually 3 to 7 business days after dispatch. "
                 "Orders over $100: message us and we'll add Extra Cover. "
                 "International: Standard $50 AUD (10 to 20 days) or Express $80 AUD (3 to 7 days), both tracked."),
    ("Packaging", "Every order is tracked and packed properly. Singles ship sleeved in a toploader inside a rigid mailer."),
    ("Returns", 'No change-of-mind returns. If something arrives damaged, faulty or not as described, '
                'you are covered under Australian Consumer Law. See the <a href="/refund">returns policy</a>.'),
    ("Questions", 'Want more photos, a video or a second opinion on condition? Text or call '
                  '<a href="tel:+61404311791">0404 311 791</a> or <a href="/#contact">send an enquiry</a>.'),
    ("Selling", 'Have cards to move on? You can <a href="/sell">sell Pokemon cards in Adelaide</a> '
                'or from anywhere in Australia. Send photos for a free written offer within 24 hours.'),
]
BUYING_ENQUIRY = ("How this piece is sold",
                  "Pieces at this level are sold by enquiry, not through the cart. "
                  "Get in touch and I'll send more photos or a video and arrange payment and delivery with you directly.")

# ---------------------------------------------------------------------------
# Buying guides shown under the grid on each category page.
# {category slug: (heading, [(sub-heading, paragraph html), ...])}
# ---------------------------------------------------------------------------
GUIDES = {
    "pokemon-cards": ("Buying Pokemon cards from High End Fire", [
        ("A collector's case, not a warehouse",
         "Each card here is one I sourced, checked over and photographed myself. Most singles are one of one: "
         "when a piece sells it moves to the <a href=\"/sold\">sold archive</a> and something new takes its place."),
        ("Raw or graded",
         "Raw cards are listed with a condition such as Mint, Near Mint or Lightly Played, and the photos show the card itself. "
         "<a href=\"/graded-cards\">Graded cards</a> come sealed in a PSA case with the grade and certification number on the label."),
        ("Where to start",
         "Browse <a href=\"/vintage-pokemon-cards\">vintage WOTC-era cards</a>, "
         "<a href=\"/japanese-pokemon-cards\">Japanese cards</a> or "
         "<a href=\"/sealed-pokemon\">sealed booster boxes</a>, or sort this page by price."),
        ("Who these cards suit",
         "Raw singles suit a collector who wants that card in the condition shown in the photos. "
         "Vintage holos suit a collector of the 1996 to 2003 era. Japanese cards suit a collector of "
         "Japanese printings. Sealed product suits someone who wants to open packs or keep a box sealed."),
    ]),
    "sealed-pokemon": ("Buying sealed Pokemon product", [
        ("What sealed means here",
         "Factory sealed and unopened: booster boxes, Elite Trainer Boxes and booster bundles. "
         "Each listing shows how many are in stock."),
        ("English and Japanese boxes",
         "Japanese and English boxes are not the same size, and pack counts differ from set to set. "
         "If a listing doesn't say how many packs are inside, <a href=\"/#contact\">ask before you buy</a>."),
        ("Shipping",
         "Dispatched within 1 business day of cleared payment. Flat $10 AUD tracked shipping Australia-wide; domestic transit is usually 3 to 7 business days after dispatch. Worldwide delivery from $50 AUD."),
        ("Who sealed product suits",
         "A booster box suits someone opening a full display, or someone keeping the box sealed. "
         "A booster bundle is a smaller sealed option. An Elite Trainer Box includes packs plus the "
         "accessories named on that listing. High End Fire does not give investment advice."),
    ]),
    "graded-cards": ("Buying PSA graded cards", [
        ("How PSA grades work",
         "PSA grades cards from 1 to 10. A 10 is Gem Mint and a 9 is Mint. Every slab carries a certification "
         "number on its label, which you can look up on PSA's website to confirm the card and grade."),
        ("Why slabs say Enquire",
         "Every slab is sold in conversation, not through the cart. You can ask for more photos or a video, "
         "and payment and delivery are arranged with you directly."),
        ("Shipping and packaging in Australia",
         "Orders are dispatched within 1 business day of cleared payment. Australian orders go tracked with "
         "Australia Post for $10 AUD; transit is usually 3 to 7 business days after dispatch. Orders over $100: "
         "message us and we'll add Extra Cover. Every order is tracked and packed properly. "
         "See the <a href=\"/#shipping\">shipping policy</a>."),
        ("Do you buy graded slabs?",
         "Yes. I buy selected high-end PSA, BGS and CGC slabs, roughly $200+ AUD, at a set percentage. "
         "Send the cert number for a free written offer within 24 hours. "
         "<a href=\"/sell\">Sell high-end cards in Adelaide</a> or see "
         "<a href=\"/sell-psa-slabs-adelaide\">how selling a slab works</a>."),
        ("Who graded cards suit",
         "A PSA slab suits a graded card collector who wants the grade and certification number on the "
         "label. Slabs are sold in conversation, with more photos or a video on request."),
        ("Is your card worth grading?",
         "It depends on the grade you expect, the grading fee and what the card sells for raw. Check recent Australian "
         "sold prices on <a href=\"https://fireprice.vercel.app\" target=\"_blank\" rel=\"noopener\">FirePrice</a>, "
         "High End Fire's Australian Pokemon card price tracker, then put your numbers into the "
         "<a href=\"https://www.essetech.com.au/kits/free/card-grading-profit-calculator-australia/\" target=\"_blank\" "
         "rel=\"noopener\">free card grading calculator</a> on the Essetech website. It works in Australian dollars."),
    ]),
    "japanese-pokemon-cards": ("Buying Japanese Pokemon cards", [
        ("Why collectors buy Japanese",
         "Japan gets promos and sets that never see an identical English release, and many collectors rate "
         "Japanese print quality highly. This page covers singles, promos and sealed boxes."),
        ("Old back cards",
         "\"Old back\" means the original Japanese card back, used until the design changed in 2001. "
         "These are the Japanese cards from the same years as the English WOTC sets."),
        ("Who Japanese cards suit",
         "Japanese singles suit a collector of Japanese printings, including promos and sets that never "
         "came out in English. Japanese sealed boxes suit someone who wants Japanese packs."),
    ]),
    "vintage-pokemon-cards": ("Buying vintage Pokemon cards", [
        ("What counts as vintage here",
         "Cards from 1996 to 2003. In English that is the Wizards of the Coast era, which ran from Base Set in 1999 "
         "to Skyridge in 2003. The Japanese cards from those years are here too."),
        ("1st Edition, Shadowless and Unlimited",
         "Early English WOTC sets were printed in more than one run. A 1st Edition card has a small stamp on the left "
         "of the artwork. Base Set also had a short Shadowless run: the artwork box has no drop shadow on the right. "
         "Unlimited copies have that shadow and no 1st Edition stamp. Each listing names the print when it is known; "
         "ask if you want that confirmed from the photos."),
        ("How condition is shown",
         "These cards are over twenty years old, so condition varies and drives the price. Each listing states the "
         "condition, and every single is photographed so you can see the card itself. Ask if you want more photos or a video. "
         "Graded vintage cards sit on the <a href=\"/graded-cards\">PSA graded cards</a> page."),
        ("Selling vintage cards?",
         "If you have Base Set, Jungle, Fossil, Team Rocket or Neo cards to move on, you can "
         "<a href=\"/sell\">sell Pokemon cards in Adelaide</a> or from anywhere in Australia. "
         "Send photos for a free written offer within 24 hours."),
        ("Who vintage cards suit",
         "Vintage cards suit a collector of the 1996 to 2003 era. Condition varies and is listed on "
         "each card. Ask for more photos or a video if you want a closer look before you buy."),
    ]),
    "dragon-ball-cards": ("Buying Dragon Ball Fusion World cards", [
        ("What's here",
         "Singles from Dragon Ball Super Card Game Fusion World, which launched in 2024: secret rares, "
         "alternate arts, gold energy markers and PSA-graded prize cards."),
        ("Who these cards suit",
         "These singles suit a Dragon Ball Fusion World collector. Graded prize cards suit a collector "
         "who wants the PSA grade and certification number on the slab."),
    ]),
    "one-piece-cards": ("Buying One Piece Card Game", [
        ("What's here",
         "One Piece Card Game is published by Bandai. Its first English set, Romance Dawn, was released in December 2022. "
         "This page holds graded singles and sealed product."),
        ("Selling One Piece cards?",
         "I buy One Piece singles, slabs and sealed product from collectors across Australia. "
         "<a href=\"/sell\">Get a free valuation</a> within 24 hours, no obligation."),
        ("Who these pieces suit",
         "A graded One Piece single suits a collector who wants the PSA grade on the slab. "
         "A factory sealed One Piece box suits someone who wants to open packs or keep the box sealed."),
    ]),
}

# Buyer notes on product pages. Built from the listing's tags, name, set and
# grade. Do not add stock counts, dispatch promises or investment claims here:
# sealed availability copy is handled separately, and prices can fall as well
# as rise. Keep customer-facing sentences free of dash punctuation.
WHO_SHIPS = ("High End Fire is an online seller based in Adelaide. "
             "Australian orders ship tracked with Australia Post for $10 AUD.")
WHO_NO_ADVICE = ("High End Fire does not give investment advice. "
                 "Card and sealed product prices can fall as well as rise.")
WHO_PHOTOS = ("Every single is photographed so you can see the card itself. "
              "Ask if you want more photos or a video before you buy.")
WHO_GIFT_SEALED = ("People also buy factory sealed product as a gift, "
                   "because it stays unopened until the buyer opens it.")

# FAQ headings on collection pages. HTML is allowed in the heading.
FAQ_HEADINGS = {
    "shop": 'SHOP <span class="gradient-text">QUESTIONS</span>',
    "pokemon-cards": 'POKEMON CARD <span class="gradient-text">QUESTIONS</span>',
    "sealed-pokemon": 'SEALED PRODUCT <span class="gradient-text">QUESTIONS</span>',
    "graded-cards": 'GRADED CARD <span class="gradient-text">QUESTIONS</span>',
    "japanese-pokemon-cards": 'JAPANESE CARD <span class="gradient-text">QUESTIONS</span>',
    "vintage-pokemon-cards": 'VINTAGE CARD <span class="gradient-text">QUESTIONS</span>',
    "dragon-ball-cards": 'DRAGON BALL <span class="gradient-text">QUESTIONS</span>',
    "one-piece-cards": 'ONE PIECE <span class="gradient-text">QUESTIONS</span>',
}

# FAQ blocks for category pages. Answers may include the same HTML links as GUIDES.
# {slug: [(question, answer html), ...]}
CATEGORY_FAQS = {
    "shop": [
        ("Where can I buy Pokemon cards in Adelaide?",
         "High End Fire is an online seller based in Adelaide. Rare Pokemon cards, PSA slabs, "
         "sealed boxes, Dragon Ball and One Piece are listed on this site. I also sell at card shows. "
         "Australian orders ship tracked for $10 AUD."),
        ("Are the cards genuine?",
         "Every card is personally inspected and photographed before it is listed. Graded slabs carry "
         "the grading company's own authenticity guarantee. If you have reasonable grounds to think an "
         "item is not authentic, see the <a href=\"/refund\">refund policy</a>."),
        ("How long does shipping take within Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch. Orders over $100: message us and we'll add Extra Cover."),
        ("What is the difference between sealed product and singles?",
         "Sealed product is factory sealed and unopened, such as a booster box, Elite Trainer Box or "
         "bundle. Singles are individual cards, either raw or graded. Raw singles are photographed. "
         "Graded cards come in a PSA case with a certification number on the label."),
        ("Do you sell PSA graded cards?",
         "Yes. Current PSA slabs are on the <a href=\"/graded-cards\">graded cards</a> page. "
         "Each slab has a cert number you can look up on PSA's website."),
    ],
    "pokemon-cards": [
        ("Where can I buy Pokemon cards in Adelaide?",
         "High End Fire is an online seller based in Adelaide. This page lists the Pokemon cards, "
         "slabs and sealed product currently for sale. Australian orders ship tracked for $10 AUD."),
        ("Are these Pokemon cards genuine?",
         "Every card is personally inspected and photographed before it is listed. Graded slabs carry "
         "the grading company's own authenticity guarantee. See the <a href=\"/refund\">refund policy</a> "
         "if you ever have an authenticity concern."),
        ("Should I buy a single or a sealed product?",
         "A single is one card, raw or graded, with photos of that card. Sealed product is a factory "
         "sealed box, Elite Trainer Box or bundle. Browse <a href=\"/sealed-pokemon\">sealed Pokemon</a> "
         "if you want packs to open or a box to keep sealed."),
        ("How are Pokemon cards shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch. Singles ship sleeved in a toploader inside a rigid mailer."),
    ],
    "sealed-pokemon": [
        ("Where can I buy a Pokemon booster box in Adelaide?",
         "Factory sealed Pokemon booster boxes, Elite Trainer Boxes and bundles listed by High End Fire "
         "are on this page. High End Fire is an online seller based in Adelaide. Australian orders ship "
         "tracked for $10 AUD."),
        ("Are these booster boxes factory sealed?",
         "Yes. Sealed listings on this page are factory sealed and unopened. Japanese and English boxes "
         "are not the same size, and pack counts differ from set to set. If a listing does not say how "
         "many packs are inside, <a href=\"/#contact\">ask before you buy</a>."),
        ("Who is a sealed Pokemon box for?",
         "A booster box suits someone who wants to open a full display, and it also suits someone who "
         "wants to keep the box sealed. A booster bundle is a smaller sealed option. An Elite Trainer Box "
         "includes packs plus the accessories named on that listing. High End Fire does not give "
         "investment advice."),
        ("How is sealed Pokemon product shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch. Worldwide delivery starts from $50 AUD."),
        ("Are sealed Pokemon products genuine?",
         "Sealed product is sold as factory sealed. Every item is personally inspected before it is listed. "
         "If you have reasonable grounds to think an item is not authentic, see the "
         "<a href=\"/refund\">refund policy</a>."),
    ],
    "graded-cards": [
        ("Where can I buy graded Pokemon cards in Australia?",
         "The PSA slabs currently in stock are listed on this page. High End Fire is an online seller based in "
         "Adelaide. Each slab is photographed, and the grade and certification number are on the listing so you "
         "can check them on PSA's website."),
        ("How do I buy graded Pokemon cards from High End Fire?",
         "Press Enquire on the slab you want. Every slab is sold in conversation: ask for "
         "more photos or a video, then payment and delivery are arranged with you directly."),
        ("Do you have PSA Pokemon cards for sale?",
         "Yes. Current PSA Pokemon slabs are listed above. Stock changes when a piece sells. Looking for a "
         "specific graded card? <a href=\"/#contact\">Send an enquiry</a> and I'll keep an eye out."),
        ("Do you buy graded slabs?",
         "Yes. I buy selected high-end PSA, BGS and CGC slabs, roughly $200+ AUD, at a set percentage. "
         "Send the cert number for a free written offer within 24 hours. You can "
         "<a href=\"/sell\">sell high-end cards in Adelaide</a> or see "
         "<a href=\"/sell-psa-slabs-adelaide\">how selling a slab works</a>."),
        ("How are graded cards shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD and are dispatched within 1 business "
         "day of cleared payment. Transit is usually 3 to 7 business days after dispatch. Orders over $100: "
         "message us and we'll add Extra Cover. Every order is tracked and packed properly."),
        ("Where can I buy a PSA 10 card in Australia?",
         "PSA 10 slabs currently listed by High End Fire are on this page, along with other PSA grades. "
         "High End Fire is an online seller based in Adelaide. Each slab is photographed, and the grade "
         "and certification number are on the listing so you can check them on PSA's website."),
        ("Are PSA slabs genuine?",
         "A PSA slab carries PSA's own grade and certification number. You can look the cert number up on "
         "PSA's website to confirm the card and grade. High End Fire also inspects each slab before it is listed."),
        ("How do I check a PSA slab is real?",
         "Look up the certification number on the PSA label on PSA's website. The card and grade should match "
         "the label. High End Fire also inspects each slab before it is listed."),
        ("Do you write Pokemon card insurance valuations?",
         "Yes. High End Fire writes Pokemon and trading card valuations for insurance claims in Adelaide and "
         "South Australia. Details are on the <a href=\"/card-insurance-valuations\">card insurance valuations</a> page."),
    ],
    "japanese-pokemon-cards": [
        ("Can I buy Japanese Pokemon cards from Australia?",
         "Yes. This page lists Japanese Pokemon cards, promos and sealed boxes from High End Fire in Adelaide, "
         "including releases that never came out in English. Australian orders ship tracked for $10 AUD."),
        ("Are Japanese Pokemon cards genuine?",
         "Every card is personally inspected and photographed before it is listed. See the "
         "<a href=\"/refund\">refund policy</a> if you ever have an authenticity concern."),
        ("How are Japanese cards shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch. Singles ship sleeved in a toploader inside a rigid mailer."),
    ],
    "vintage-pokemon-cards": [
        ("Where can I buy vintage Pokemon cards in Australia?",
         "This page lists vintage Pokemon cards from 1996 to 2003, including English Wizards of the Coast "
         "holos and Japanese old back cards. High End Fire is an online seller based in Adelaide. "
         "Australian orders ship tracked for $10 AUD."),
        ("How is condition shown on vintage cards?",
         "These cards are over twenty years old, so condition varies and drives the price. Each listing "
         "states the condition, and every single is photographed so you can see the card itself."),
        ("Are vintage Pokemon cards genuine?",
         "Every card is personally inspected and photographed before it is listed. Graded vintage cards "
         "sit on the <a href=\"/graded-cards\">PSA graded cards</a> page. See the "
         "<a href=\"/refund\">refund policy</a> for authenticity concerns."),
    ],
    "dragon-ball-cards": [
        ("Where can I buy Dragon Ball Fusion World cards in Australia?",
         "This page lists Dragon Ball Super Card Game Fusion World singles from High End Fire in Adelaide, "
         "including secret rares, alternate arts, gold energy markers and PSA graded prize cards. "
         "Australian orders ship tracked for $10 AUD."),
        ("Are Dragon Ball cards genuine?",
         "Every card is personally inspected and photographed before it is listed. Graded slabs carry "
         "the grading company's own authenticity guarantee."),
        ("How are Dragon Ball cards shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch."),
    ],
    "one-piece-cards": [
        ("Where can I buy One Piece Card Game products in Australia?",
         "This page lists One Piece Card Game singles and sealed product from High End Fire in Adelaide. "
         "Australian orders ship tracked for $10 AUD."),
        ("Are One Piece cards and sealed boxes genuine?",
         "Every item is personally inspected before it is listed. Graded slabs carry the grading company's "
         "own authenticity guarantee. Sealed product is sold as factory sealed."),
        ("How are One Piece orders shipped in Australia?",
         "Australian orders ship tracked with Australia Post for $10 AUD. Transit is usually 3 to 7 "
         "business days after dispatch."),
    ],
}

# Visible date and key facts on /vintage-pokemon-cards. Facts already published
# on that page, the Japanese buying guide, or the sell page. No stock counts.
VINTAGE_UPDATED = ("2026-12-27", "Updated 27 December 2026")
VINTAGE_KEY_FACTS_CAPTION = "Vintage Pokemon cards at High End Fire: key facts"
VINTAGE_KEY_FACTS = [
    ("Era",
     "Cards from 1996 to 2003. These cards are over twenty years old, so condition varies and drives the price."),
    ("English sets",
     "The Wizards of the Coast era, from Base Set in 1999 to Skyridge in 2003. This page covers Base Set, Jungle, Fossil, Team Rocket and Neo era holos."),
    ("Japanese cards",
     "Japanese old back cards from those years. Old back means the original Japanese card back, used until the design changed in 2001."),
    ("Photos and condition",
     "Each listing states the condition, and every single is photographed so you can see the card itself."),
    ("Seller and shipping",
     "High End Fire is an online seller based in Adelaide. Australian orders ship tracked for $10 AUD."),
    ("Selling cards",
     'You can <a href="/sell">sell Pokemon cards in Adelaide</a> or from anywhere in Australia. Send photos for a free written offer within 24 hours.'),
]

# Visible date and key facts on /graded-cards. Facts already published on that
# page, the catalogue, the slab rail, sell pages, or the insurance valuation
# page. No stock counts or invented prices.
GRADED_UPDATED = ("2026-12-30", "Updated 30 December 2026")
GRADED_KEY_FACTS_CAPTION = "PSA graded Pokemon cards at High End Fire: key facts"
GRADED_KEY_FACTS = [
    ("Graders held",
     "PSA. Graded slabs listed for sale are PSA graded."),
    ("Photos",
     "Every slab is photographed."),
    ("How to buy",
     "Every slab is sold by enquiry. Ask for more photos or a video before you commit."),
    ("Price",
     "Enquire for price."),
    ("PSA cert",
     'Every slab carries a certification number on its label, which you can look up on '
     '<a href="https://www.psacard.com/cert" target="_blank" rel="noopener">PSA\'s website</a> '
     "to confirm the card and grade."),
    ("Seller and shipping",
     "High End Fire is an online seller based in Adelaide. Australian orders ship tracked for $10 AUD."),
    ("Recent AU sold prices",
     'For recent Australian sold prices, use <a href="https://fireprice.vercel.app" target="_blank" rel="noopener">FirePrice</a>, '
     "High End Fire's Pokemon card price tracker."),
    ("Selling slabs",
     'High End Fire buys selected high-end PSA, BGS and CGC slabs, roughly $200+ AUD. See '
     '<a href="/sell-psa-slabs-adelaide">how selling a slab works</a>.'),
    ("Insurance valuations",
     'Written Pokemon and trading card valuations for insurance claims are on the '
     '<a href="/card-insurance-valuations">card insurance valuations</a> page.'),
]


# ---------------------------------------------------------------------------
# Contact details and channels used across the site chrome.
# ---------------------------------------------------------------------------
PHONE = "0404 311 791"
PHONE_TEL = "+61404311791"
YOUTUBE = "https://www.youtube.com/@HighEndFire"
TIKTOK = "https://tiktok.com/@highendfire"
INSTAGRAM = "https://instagram.com/highendfire_"

# Another name a card goes by. Shown in the H1, title, meta description,
# image alt text and Product schema. Only add a nickname that is already in
# the listing data (name or description). Do not invent collector slang.
# {slug: name}
AKA = {
    "mew-ex-232": "Bubble Mew",
}

# Search forms of a name that already appears in the listing, such as
# dropping a possessive. Used in the title and meta when the official name
# is longer. {slug: name}
SEARCH_ALIAS = {
    "tohoku-pikachu-088-sm-p": "Tohoku Pikachu",
}

# Longer search-snippet leads for high-impression product pages whose
# generated meta description was under 125 characters. Price and availability
# are still filled in from shop.html. Do not invent ratings, reviews or stock.
META_LEADS = {
    "mew-ex-232":
        "Bubble Mew: Mew ex 232/091 Special Illustration Rare, Paldean Fates",
    "charizard-vmax-swsh261-promo":
        "Charizard VMAX SWSH261 Black Star Promo from the Charizard Ultra-Premium Collection",
    "rayquaza-vmax-tg20-silver-tempest":
        "Rayquaza VMAX TG20/TG30 Silver Tempest Trainer Gallery, Hideki Ishikawa artwork",
    "charizard-vstar-swsh262-promo":
        "Charizard VSTAR SWSH262 Promo from the Charizard Ultra-Premium Collection",
    "mewtwo-10-base-set":
        "1999 Pokemon Base Set Mewtwo Holo 10/102, illustrated by Ken Sugimori",
    "gengar-mimikyu-gx-53-team-up":
        "Gengar and Mimikyu GX 53/181 Team Up, Mitsuhiro Arita TAG TEAM artwork",
}

# ---------------------------------------------------------------------------
# YouTube Shorts. SHORTS is the homepage "From the table" row and the /videos
# page, in this order. PRODUCT_SHORTS puts a "Seen on our channel" block on a
# product page and a badge on its homepage card. Titles as published, minus
# the hashtags.
# ---------------------------------------------------------------------------
SHORTS = [
    ("SzvopLHwmyo", "Kid Nearly Destroyed my Bubble Mew"),
    ("rHC1uq6N6mc", "He Walked Away From Bubble Mew… Then Came Back"),
    ("kvmVOMZ6OiU", "Too excited for the Gollispod card he forgot to shake my hand"),
    ("oonGsvxtQ7E", "Humble Kid. First Show. Absolute Monster Pull"),
    ("W-Pcsr5NRbU", "The Art of the Deal"),
    ("pn2HnZdYBSc", "This Guy Became a Vendor At MY Vendor Table"),
    ("Q3OLzSy7dnU", "One Wants Eevee… The Other Wants the $25K Goku"),
    ("TUbjNcBYykw", "Is This $20K Gold Star Pikachu Polished?"),
    ("Hmq6hCKLIZI", "Tyre Kickers Galore! (Blue Bottom Romance Dawn)"),
]
# Shorts that only appear on the /videos page and their product pages.
SHORTS_EXTRA = [
    ("r4z6eGlz4x8", "Bubble Mew Got Him Desperate!"),
    ("Z6vDzMDQ4eU", "For Sale: Blue Bottom Romance Dawn Booster, Sealed"),
    ("HXU-N80Fa10", "A One Piece Blue Bottom is like buying Pokemon Base Set in the 90s"),
    ("5RvKZ-f9_U0", "Pitch Black: Sleeper Set?"),
    ("WX67A7lIMk0", "One day! (Shining Mew CoroCoro)"),
]
PRODUCT_SHORTS = {
    "mew-ex-232": ["SzvopLHwmyo", "rHC1uq6N6mc", "r4z6eGlz4x8"],
    "op-romance-dawn-blue": ["Hmq6hCKLIZI", "Z6vDzMDQ4eU", "HXU-N80Fa10"],
    "pikachu-001-gold-star-gift-box-psa9": ["TUbjNcBYykw"],
    "pitch-black-booster-box": ["5RvKZ-f9_U0"],
    "pitch-black-etb": ["5RvKZ-f9_U0"],
    "pitch-black-booster-bundle": ["5RvKZ-f9_U0"],
    "shining-mew-corocoro": ["WX67A7lIMk0"],
}

# The slab rail (/slab-rail). id, product slug, short name for the plain list,
# name, PSA grade, cert number, what it is, wall colour. The id names the
# cut-out pictures in images/slab-rail/, so a new slab needs those first.
RAIL = [
    ("charizard", "charizard-092-stormfront-jp-psa10", "Charizard, PSA 10",
     "Charizard Holo, Japanese Stormfront", "PSA 10 Gem Mint", "67955606",
     "Card 092 from the 2008 Japanese Stormfront set.", "#e0835e"),
    ("pikachu", "pikachu-001-gold-star-gift-box-psa9", "Pikachu Gold Star, PSA 9",
     "Pikachu Gold Star, Gift Box Mew", "PSA 9 Mint", "74975848",
     "Card 001 from the 2006 Japanese Gift Box Mew.", "#efc658"),
    ("lugia", "shining-lugia-sm82-promo-psa10", "Shining Lugia, PSA 10",
     "Shining Lugia SM82 Promo", "PSA 10 Gem Mint", "41404886",
     "The 2017 Black Star Promo, holo.", "#a6c8e6"),
    ("mewtwo", "mewtwo-holo-delta-species-psa9", "Mewtwo, PSA 9",
     "Mewtwo Holo, EX Delta Species", "PSA 9 Mint", "27044965",
     "Card 12 from the 2005 EX Delta Species set.", "#c8b5e2"),
    ("goku", "son-goku-fp001-fusion-world-psa10", "Son Goku, PSA 10",
     "Son Goku FP-001 Top Prize", "PSA 10 Gem Mint", "97558973",
     "A 2024 Dragon Ball Fusion World prize card, number 216 of 777.", "#f0a765"),
    ("nami", "nami-007-op06-treasure-rare-psa10", "Nami, PSA 10",
     "Nami OP06 Treasure Rare", "PSA 10 Gem Mint", "89262433",
     "Card 007 from the 2024 One Piece set OP06.", "#86cbbd"),
]
