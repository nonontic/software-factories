#!/usr/bin/env bash
# Assemble the GitHub Pages site into build/_site (same layout the pages.yml workflow deploys).
#   scripts/build_site.sh              bundle the Markdown viewer (npm ci) and assemble
#   scripts/build_site.sh --no-bundle  assemble only, using the committed docs/assets/js output
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"
OUT="${SITE_OUT:-build/_site}"

if [[ "${1:-}" != "--no-bundle" ]]; then
  (cd site-src && npm ci --ignore-scripts --no-audit --no-fund && npm run build)
fi
[[ -f docs/assets/js/md-viewer.js ]] || { echo "missing docs/assets/js/md-viewer.js (run without --no-bundle)" >&2; exit 1; }

rm -rf "$OUT"
mkdir -p "$OUT/diagrams"
cp -R docs/. "$OUT/"
cp -R paper "$OUT/paper"
cp -R diagrams/out "$OUT/diagrams/out"
cp -R model ontology graph "$OUT/"
cp README.md CONTRIBUTING.md "$OUT/"
touch "$OUT/.nojekyll"
find "$OUT" -name '.DS_Store' -delete
echo "site assembled in $OUT ($(du -sh "$OUT" | cut -f1))"
