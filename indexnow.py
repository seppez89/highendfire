#!/usr/bin/env python3
"""Submit canonical sitemap URLs after deployment. No paid API or account needed."""
import json, subprocess, sys, xml.etree.ElementTree as ET
from pathlib import Path
ROOT = Path(__file__).resolve().parent
HOST = "highendfire.com.au"
KEY = "62a244d03fde669e692299f4ec655858"
ns = {"s": "http://www.sitemaps.org/schemas/sitemap/0.9"}
urls = [e.text for e in ET.parse(ROOT / "sitemap.xml").findall("s:url/s:loc", ns)]
assert urls and all(u.startswith("https://" + HOST + "/") for u in urls)
payload = json.dumps({"host": HOST, "key": KEY, "keyLocation": f"https://{HOST}/{KEY}.txt", "urlList": urls})
r = subprocess.run(["curl", "--silent", "--show-error", "--max-time", "30", "--output", "/dev/null", "--write-out", "%{http_code}", "--request", "POST", "https://api.indexnow.org/indexnow", "--header", "Content-Type: application/json", "--data-binary", "@-"], input=payload, text=True, capture_output=True)
print(f"IndexNow: {len(urls)} canonical URLs; HTTP {r.stdout}")
if r.returncode or r.stdout not in ("200", "202"):
    print(r.stderr, file=sys.stderr); sys.exit(1)
