#!/usr/bin/env python3
"""
Build the High End Fire "free pack" QR label — 4x6 inch shipping-label size.

    pip3 install segno pillow
    python3 build-label.py

Outputs into show-kit/labels/:
    label-4x6-colour.pdf / .png    full-brand, for inkjet/laser sticker stock
                                   or a print shop
    label-4x6-mono.pdf   / .png    high-contrast black-on-white, for a DIRECT
                                   THERMAL label printer (Rollo, Zebra, Munbyn)
    label-a4-2up.pdf               two colour labels on one A4 page, for a
                                   normal printer + scissors

WHY TWO VERSIONS
    A direct thermal printer has no ink — it burns a monochrome image. Feed it
    the dark-background design and every solid area comes out as a slow, smeary
    black block that eats the print head. The mono file is the one to send to a
    label printer; the colour one is for anything that actually prints colour.

THE QR
    Points at https://highendfire.com.au/review, never at Google. That page
    decides where people go, so the Google link can change without reprinting
    a single label. Error correction is 'h' (30%) and border=4 (the QR spec's
    mandatory quiet zone) so it survives print wear and bad hall lighting.
    Never shrink the border and never make the code transparent.
"""

import base64
import pathlib
import shutil
import subprocess
import sys

try:
    import segno
except ImportError:
    sys.exit("segno not installed — run: pip3 install segno")

try:
    from PIL import Image
except ImportError:
    sys.exit("pillow not installed — run: pip3 install pillow")

# ─────────────────────────────────────────────────────────── edit these
TARGET_URL  = "https://highendfire.com.au/review"
DISPLAY_URL = "highendfire.com.au/review"
EVENT_LABEL = "CARD SHOW"

STEPS = [
    ("1", "Buy any card", "even a $1 one"),
    ("2", "Enter your email", "takes 10 seconds"),
    ("3", "Leave a Google review", "in your own words"),
]
PAYOFF = "Show me the screen — pack's yours"
# ──────────────────────────────────────────────────────────────────────

HERE = pathlib.Path(__file__).parent
OUT  = HERE / "labels"
OUT.mkdir(exist_ok=True)

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
if not pathlib.Path(CHROME).exists():
    sys.exit(f"Chrome not found at {CHROME} — needed to render the PDF/PNG.")


# ───────────────────────────────────────────────────────────── QR codes
qr = segno.make(TARGET_URL, error="h")
qr.save(OUT / "qr-label.png", scale=40, dark="#0A0A0A", light="#FFFFFF", border=4)
print(f"QR   → {TARGET_URL}  (version {qr.version}, error {qr.error})")


# ─────────────────────────────────────────────────────────────── assets
IMAGES = HERE.parent / "images"

# White-on-transparent original, used as-is on the dark colour label.
logo_white = HERE / "label-logo-white.png"
if not logo_white.exists():
    subprocess.run(["sips", "-Z", "900", str(IMAGES / "logo-dark.png"),
                    "--out", str(logo_white)], check=True, capture_output=True)

# Same file recoloured to black for the mono label — the real logo artwork,
# just inverted. Never redraw the mark.
logo_black = HERE / "label-logo-black.png"
if not logo_black.exists() or logo_black.stat().st_mtime < logo_white.stat().st_mtime:
    im = Image.open(logo_white).convert("RGBA")
    px = im.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            if a:
                px[x, y] = (0, 0, 0, a)
    im.save(logo_black)


def b64(path):
    return base64.b64encode(pathlib.Path(path).read_bytes()).decode()

QR_B64          = b64(OUT / "qr-label.png")
LOGO_WHITE_B64  = b64(logo_white)
LOGO_BLACK_B64  = b64(logo_black)


# ───────────────────────────────────────────────────────────────── HTML
FONTS = ("https://fonts.googleapis.com/css2?"
         "family=Bebas+Neue&family=DM+Sans:wght@400;500;700&display=swap")


def steps_html(mono=False):
    rows = []
    for n, title, note in STEPS:
        rows.append(
            f'<li class="s"><span class="s__n">{n}</span>'
            f'<span class="s__t">{title}<em>{note}</em></span></li>'
        )
    return "\n        ".join(rows)


def label_body(mono):
    """One 4x6 label. Same structure both ways; only the palette changes."""
    logo = LOGO_BLACK_B64 if mono else LOGO_WHITE_B64
    return f"""
  <div class="label">
    <img class="logo" src="data:image/png;base64,{logo}" alt="High End Fire Collectables">

    <p class="kicker">{EVENT_LABEL} · FREE BOOSTER PACK</p>
    <h1 class="h1">FREE PACK</h1>

    <!-- The QR always sits on a solid white plinth. A code printed onto a dark
         or textured background is the single most common reason a scan fails
         at a table. -->
    <div class="plinth">
      <img class="qr" src="data:image/png;base64,{QR_B64}" alt="Scan to claim your free booster pack">
      <p class="scan">POINT YOUR CAMERA HERE</p>
    </div>

    <ol class="steps">
        {steps_html(mono)}
    </ol>

    <p class="payoff">{PAYOFF}</p>
    <p class="url">{DISPLAY_URL}</p>
  </div>"""


LABEL_CSS = """
  *{box-sizing:border-box;margin:0;padding:0;
    -webkit-print-color-adjust:exact;print-color-adjust:exact}
  body{font-family:'DM Sans',-apple-system,sans-serif}

  /* 7mm/8mm of padding is the print safe zone, not decoration. A thermal
     printer drifts a millimetre or two as the gap sensor finds each label and
     a trimmed sticker is never cut dead on the line, so nothing that has to
     survive gets closer than this to the edge. */
  .label{
    width:100mm;height:150mm;overflow:hidden;position:relative;
    display:flex;flex-direction:column;align-items:center;text-align:center;
    padding:7mm 8mm;
  }
  .logo{width:24mm;height:auto;display:block;margin-bottom:1.3mm}

  .kicker{font-size:2.5mm;font-weight:700;letter-spacing:.22em;margin-bottom:1.2mm}
  /* One line, sized so it still fills the width at 88mm of content. Two
     lines at this weight pushed the steps clean off the bottom of the label. */
  .h1{font-family:'Bebas Neue',Impact,sans-serif;font-size:14mm;line-height:.86;
      letter-spacing:.01em;margin-bottom:2mm}

  /* QR plinth — pure white, always. */
  .plinth{background:#FFFFFF;border-radius:3mm;padding:2.4mm 2.4mm 1.6mm;
          width:48mm;margin-bottom:2.6mm}
  .qr{display:block;width:100%;height:auto;image-rendering:pixelated}
  .scan{font-size:2.5mm;font-weight:700;letter-spacing:.15em;color:#0A0A0A;margin-top:1.4mm}

  .steps{list-style:none;width:100%;display:flex;flex-direction:column;gap:1.2mm;
         margin-bottom:2.4mm}
  .s{display:flex;align-items:center;gap:2.2mm;text-align:left;
     padding:1.3mm 2.2mm;border-radius:2mm}
  .s__n{flex:0 0 auto;width:5.4mm;height:5.4mm;border-radius:50%;
        display:grid;place-items:center;
        font-family:'Bebas Neue',Impact,sans-serif;font-size:3.6mm;line-height:1}
  .s__t{font-size:3.4mm;font-weight:700;line-height:1.15}
  .s__t em{display:block;font-style:normal;font-weight:400;font-size:2.6mm;
           margin-top:.3mm}

  .payoff{font-family:'Bebas Neue',Impact,sans-serif;font-size:4.6mm;
          letter-spacing:.04em;margin-top:auto}
  .url{font-size:2.7mm;font-weight:500;letter-spacing:.03em;margin-top:1.2mm}
"""

COLOUR_CSS = """
  .label{
    background:radial-gradient(120% 78% at 50% 4%,#2A201B 0%,#14110F 62%);
    color:#FFFFFF;
  }
  .label::before{
    content:'';position:absolute;left:50%;top:30%;width:150%;aspect-ratio:1;
    transform:translate(-50%,-50%);pointer-events:none;
    background:radial-gradient(circle,rgba(232,50,27,.40) 0%,rgba(232,50,27,0) 62%);
  }
  .label > *{position:relative}
  .kicker{color:#FF7040}
  .h1{background:linear-gradient(180deg,#FFB183 0%,#FF7040 34%,#E8321B 100%);
      -webkit-background-clip:text;background-clip:text;color:transparent}
  .plinth{box-shadow:0 2mm 6mm rgba(0,0,0,.45)}
  .s{background:rgba(255,255,255,.07);border:.3mm solid rgba(255,255,255,.14)}
  .s__n{background:linear-gradient(135deg,#E05C2A,#FF7040);color:#FFFFFF}
  .s__t{color:#FFFFFF}
  .s__t em{color:rgba(255,255,255,.62)}
  .payoff{color:#FF8A5C}
  .url{color:rgba(255,255,255,.55)}
"""

# No large solid fills anywhere — a thermal head burns every black pixel, so a
# dark background is slow, smeary and shortens the head's life.
MONO_CSS = """
  /* The frame is INSET from the label edge, never a border on the page box.
     Thermal stock drifts a millimetre or two as the gap sensor finds each
     label, so a rule sitting exactly on the edge prints thick on one side and
     clipped off on the other every time. 3.5mm in is past that drift, and the
     content is padded to sit inside the frame rather than under it. */
  .label{background:#FFFFFF;color:#000000}
  .label::after{
    content:'';position:absolute;inset:3.5mm;border:.6mm solid #000000;
    border-radius:2.5mm;pointer-events:none;
  }
  .kicker{color:#000000}
  .h1{color:#000000}
  .plinth{padding:1.6mm 1.6mm 1.2mm;border:.4mm solid #000000}
  .s{border:.4mm solid #000000}
  .s__n{border:.4mm solid #000000;color:#000000;font-weight:700}
  .s__t{color:#000000}
  .s__t em{color:#333333}
  .payoff{color:#000000}
  .url{color:#000000}
"""


def page(title, extra_css, body, page_size="100mm 150mm"):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<title>{title}</title>
<link href="{FONTS}" rel="stylesheet">
<style>
  @page {{ size: {page_size}; margin: 0; }}
{LABEL_CSS}
{extra_css}
</style>
</head>
<body>
{body}
</body>
</html>
"""


# ─────────────────────────────────────────────────────────────── render
def render(html_path, pdf_path=None, png_path=None, px=None):
    """Headless Chrome. --virtual-time-budget waits for the webfonts; without
    it the text renders in a fallback face and every size shifts."""
    url = html_path.resolve().as_uri()
    base = [CHROME, "--headless", "--disable-gpu", "--no-sandbox",
            "--virtual-time-budget=6000", "--hide-scrollbars"]
    if pdf_path:
        subprocess.run(base + ["--no-pdf-header-footer",
                               f"--print-to-pdf={pdf_path}", url],
                       check=True, capture_output=True)
        print(f"PDF  → {pdf_path.relative_to(HERE)}")
    if png_path:
        # CSS inches are 96 px; 300 DPI needs a 3.125x device scale factor,
        # which turns the 384x576 CSS page into an exact 1200x1800 bitmap.
        w, h = px
        subprocess.run(base + ["--force-device-scale-factor=3.125",
                               f"--window-size={w // 3.125:.0f},{h // 3.125:.0f}",
                               f"--screenshot={png_path}", url],
                       check=True, capture_output=True)
        got = Image.open(png_path).size
        print(f"PNG  → {png_path.relative_to(HERE)}  {got[0]}x{got[1]} (300 DPI)")


variants = [
    ("colour", COLOUR_CSS, "High End Fire — Free Pack Label (colour)"),
    ("mono",   MONO_CSS,   "High End Fire — Free Pack Label (thermal / mono)"),
]

for name, css, title in variants:
    html = OUT / f"label-4x6-{name}.html"
    html.write_text(page(title, css, label_body(name == "mono")))
    render(html,
           pdf_path=OUT / f"label-4x6-{name}.pdf",
           png_path=OUT / f"label-4x6-{name}.png",
           px=(1200, 1800))

# ── A4 backup: two colour labels on one page, for a normal printer + scissors.
#
# LANDSCAPE, side by side. Portrait cannot hold two of these: 150mm + 150mm is
# 300mm on a 297mm page, and the second label silently prints clipped. Landscape
# gives 297mm of width for 100mm + 100mm, with room left for the ~5mm of margin
# a home printer cannot print into.
a4_css = COLOUR_CSS + """
  body{background:#FFFFFF;width:297mm;height:210mm;
       display:flex;flex-direction:row;align-items:center;justify-content:center;gap:12mm}
  .label{flex:0 0 auto;border-radius:2mm;
         outline:.3mm dashed rgba(0,0,0,.4);outline-offset:2mm}
"""
a4 = OUT / "label-a4-2up.html"
a4.write_text(page("High End Fire — Free Pack Labels (A4 landscape, 2-up)", a4_css,
                   label_body(False) + label_body(False), page_size="A4 landscape"))
render(a4, pdf_path=OUT / "label-a4-2up.pdf")

print("\nDone. Files in show-kit/labels/")
print("  Thermal label printer (Rollo/Zebra) → label-4x6-mono.png or .pdf")
print("  Colour sticker stock / print shop   → label-4x6-colour.pdf")
print("  Ordinary A4 printer + scissors      → label-a4-2up.pdf")
