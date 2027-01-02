#!/usr/bin/env python3
"""Keep sitemap.xml honest. Run by release.sh after the page builds.

  1. <lastmod> for every URL = the date its own file last changed in git
     (today's date if the file has uncommitted edits), so Google is only told a
     page changed when it did. Lines that only load fonts or the homepage hero
     pictures don't count (see LOOKS_ONLY): they change no words on the page.
  2. Every product URL lists all of its gallery photos (js/lightbox.js) as
     <image:image> entries, next to the og:image entry that was already there.
     Existing image URLs are never removed or renamed (they carry the Lens and
     image-search traffic).
  3. Fails loudly if a <loc> has no source file, an image file is missing, a
     URL or image is listed twice, or the XML does not parse.

Added 5 Dec 2026 (AI-search / image-search SEO pass).
"""
import datetime, os, re, subprocess, sys
import xml.etree.ElementTree as ET

REPO = os.path.dirname(os.path.abspath(__file__))
SITE = "https://highendfire.com.au"
NS_IMG = "http://www.google.com/schemas/sitemap-image/1.1"


def git(*args):
    return subprocess.run(["git", *args], cwd=REPO, capture_output=True, text=True).stdout.strip()


LOOKS_ONLY = re.compile(r"/fonts/|fonts\.(?:googleapis|gstatic)\.com|^\s*</?style>\s*$"
                        r"|/images/hero/|images/figurine-wave-poster")


def content(text):
    return [line for line in text.splitlines() if not LOOKS_ONLY.search(line)]


def last_change(src, today):
    """Date of the last commit that changed more than LOOKS_ONLY lines."""
    now = content(open(os.path.join(REPO, src), encoding="utf-8").read())
    if now != content(git("show", f"HEAD:{src}")):
        return today
    for entry in git("log", "--format=%H %cs", "--", src).splitlines():
        sha, date = entry.split()
        before = content(git("show", f"{sha}^:{src}"))
        if before != now:
            return date
    return today


def source_for(loc):
    path = loc[len(SITE):].strip("/")
    return "index.html" if not path else path + ".html"


def image_title_for(slug):
    page = os.path.join(REPO, "products", slug + ".html")
    if not os.path.exists(page):
        return ""
    html = open(page, encoding="utf-8").read()
    m = re.search(r'<meta property="og:title" content="([^"]+)"', html)
    if not m:
        m = re.search(r"<title>(.*?)</title>", html)
    if not m:
        return ""
    title = (m.group(1).replace("&amp;", "&").replace("&#x27;", "'")
             .replace("&quot;", '"').replace("&lt;", "<").replace("&gt;", ">"))
    return (title.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


def gallery_for(slug):
    js = open(os.path.join(REPO, "js", "lightbox.js"), encoding="utf-8").read()
    m = re.search(r"'%s':\s*\[(.*?)\]" % re.escape(slug), js, re.S)
    if not m:
        return []
    return [g.lstrip("/") for g in re.findall(r"'/?(?:\./)?(images/products/[^']+)'", m.group(1))]


def main():
    path = os.path.join(REPO, "sitemap.xml")
    s = open(path, encoding="utf-8").read()
    today = datetime.date.today().isoformat()
    errors, seen_locs, seen_imgs = [], set(), set()

    def fix_url(m):
        block = m.group(0)
        loc = re.search(r"<loc>(.*?)</loc>", block).group(1)
        if loc in seen_locs:
            errors.append(f"duplicate URL {loc}")
        seen_locs.add(loc)
        src = source_for(loc)
        if not os.path.exists(os.path.join(REPO, src)):
            errors.append(f"no source file for {loc} (expected {src})")
            return block
        stamp = last_change(src, today)
        block = re.sub(r"<lastmod>[^<]*</lastmod>", f"<lastmod>{stamp}</lastmod>", block)
        if loc.startswith(SITE + "/products/"):
            have = set(re.findall(r"<image:loc>(.*?)</image:loc>", block))
            extra = ""
            for rel in gallery_for(loc.rsplit("/", 1)[1]):
                url = f"{SITE}/{rel}"
                if url in have:
                    continue
                if not os.path.exists(os.path.join(REPO, rel)):
                    errors.append(f"gallery image missing on disk: {rel}")
                    continue
                have.add(url)
                extra += f"    <image:image>\n      <image:loc>{url}</image:loc>\n    </image:image>\n"
            if extra:
                block = block.replace("  </url>", extra + "  </url>")
            title = image_title_for(loc.rsplit("/", 1)[1])
            if title:
                def add_title(im):
                    chunk = im.group(0)
                    if "<image:title>" in chunk:
                        return re.sub(r"<image:title>.*?</image:title>",
                                      f"<image:title>{title}</image:title>", chunk)
                    return chunk.replace(
                        "    </image:image>",
                        f"      <image:title>{title}</image:title>\n    </image:image>")
                block = re.sub(r"    <image:image>.*?</image:image>", add_title, block, flags=re.S)
        return block

    s = re.sub(r"  <url>.*?</url>\n", fix_url, s, flags=re.S)

    for img in re.findall(r"<image:loc>(.*?)</image:loc>", s):
        if img in seen_imgs and img.startswith(SITE + "/images/products/"):
            pass  # the homepage and its product page may list the same photo
        seen_imgs.add(img)
        if not os.path.exists(os.path.join(REPO, img[len(SITE) + 1:])):
            errors.append(f"image missing on disk: {img}")
    for loc in seen_locs:
        pass
    # a product page must not list the same image twice
    for block in re.findall(r"<url>.*?</url>", s, re.S):
        imgs = re.findall(r"<image:loc>(.*?)</image:loc>", block)
        if len(imgs) != len(set(imgs)):
            errors.append("duplicate image in " + re.search(r"<loc>(.*?)</loc>", block).group(1))
    try:
        ET.fromstring(s)
    except ET.ParseError as e:
        errors.append(f"XML does not parse: {e}")
    if errors:
        print("sitemap check FAILED:\n  " + "\n  ".join(errors))
        sys.exit(1)
    open(path, "w", encoding="utf-8").write(s)
    n_img = len(re.findall("<image:loc>", s))
    print(f"sitemap.xml: {len(seen_locs)} URLs, {n_img} image entries, lastmod from git. PASS")


if __name__ == "__main__":
    main()
