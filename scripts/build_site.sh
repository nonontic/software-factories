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
cp -R model ontology graph research spec "$OUT/"
cp README.md CONTRIBUTING.md "$OUT/"

# Docs hub: one card per spec/*.md, generated here so new chapters appear without editing index.html.
python3 - "$OUT" <<'PY'
import html, pathlib, re, sys
out = pathlib.Path(sys.argv[1]); idx = out / "index.html"; cards = []
files = sorted(p.name for p in pathlib.Path("spec").glob("*.md"))
files.sort(key=lambda n: (n != "README.md", n))
for n in files:
    text = pathlib.Path("spec", n).read_text(encoding="utf-8")
    m = re.search(r"^#\s+(.+)$", text, re.M)
    title = html.escape(m.group(1).strip() if m else n)
    if n == "README.md":
        title, desc = "Build specification", "Software factory build specification: index, status and reading order for the chapters below."
    else:
        desc = "Specification chapter " + html.escape(n)
    path = "spec/" + n
    cards.append(f'        <article class="card"><h3>{title}</h3><p>{desc}</p><div class="row"><button class="open" type="button" data-md="{path}" aria-label="Open {title} in the viewer">Read here</button><a href="{path}" download>Download .md</a><a href="https://raw.githubusercontent.com/nonontic/software-factories/main/{path}" target="_blank" rel="noopener">raw</a></div></article>')
s = idx.read_text(encoding="utf-8")
assert "<!--SPEC-CARDS-->" in s
idx.write_text(s.replace("<!--SPEC-CARDS-->", "\n".join(cards)), encoding="utf-8")
print(f"spec cards: {len(cards)}")
PY
touch "$OUT/.nojekyll"
find "$OUT" -name '.DS_Store' -delete
echo "site assembled in $OUT ($(du -sh "$OUT" | cut -f1))"
