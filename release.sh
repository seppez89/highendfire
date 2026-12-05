#!/bin/bash
# One command to rebuild, check and (optionally) ship highendfire.com.au.
#
#   ./release.sh            rebuild everything from shop.html + check (pushes nothing)
#   ./release.sh --push     same, then pull --rebase and push main (Vercel deploys main)
#
# Order matters: sales rewrite shop.html first, then every generated file is rebuilt
# from it, then the checks prove the feed, product pages and catalogue.json agree
# with shop.html. Forgetting build-merchant-feed.py after a price edit was the
# classic way the Merchant feed drifted from the page.
# Added 22 Nov 2026 (AI ecosystem audit, Week 2).
set -euo pipefail
cd "$(dirname "$0")"
PUSH=0; [ "${1:-}" = "--push" ] && PUSH=1
step() { printf '\n== %s\n' "$*"; }

step "1/8 apply-sales.py";          python3 apply-sales.py
step "2/8 build-site.py";           python3 build-site.py
step "3/8 build-product-pages.py";  python3 build-product-pages.py
step "4/8 build-merchant-feed.py";  python3 build-merchant-feed.py
step "5/8 build-whatnot-csv.py";    python3 build-whatnot-csv.py
step "6/8 build-catalogue-json.py"; python3 build-catalogue-json.py
step "7/8 update-sitemap.py";       python3 update-sitemap.py
step "8/8 checks";                  python3 check-shop.py

[ "$PUSH" = 1 ] || { printf '\nRebuild + checks passed. Nothing pushed. Commit, then run: ./release.sh --push\n'; exit 0; }

# build-merchant-feed.py stamps <lastBuildDate> on every run; a timestamp-only
# change isn't real drift, so drop it instead of blocking the push.
if git diff --quiet -I '<lastBuildDate>' -- feeds/products.xml; then
  git checkout -q -- feeds/products.xml
fi
if ! git diff --quiet || ! git diff --cached --quiet; then
  echo; echo "STOP: the rebuild left uncommitted changes to tracked files:"; git status -s --untracked-files=no
  echo "Review and commit them, then run --push again."; exit 1
fi
step "pull --rebase"; git pull --rebase -q origin main
python3 check-shop.py >/dev/null || { echo "Checks fail after pulling. Not pushing."; exit 1; }
step "push"; git push -q origin main
printf '\nShipped %s. Vercel deploys main; check https://highendfire.com.au in about a minute.\n' "$(git rev-parse --short HEAD)"
