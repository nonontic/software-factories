#!/usr/bin/env python3
"""Check that every relative href/src/data-md/data-full/data-png in the built index.html resolves in the site."""
import re, sys, pathlib
site = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "build/_site")
html = (site / "index.html").read_text(encoding="utf-8")
bad = []; n = 0
for m in re.finditer(r'(?:href|src|data-full|data-png|data-md)="([^"]+)"', html):
    v = m.group(1)
    if re.match(r"^([a-z][a-z0-9+.-]*:|//|#)", v, re.I) or v in ("./",):
        continue
    n += 1
    if not (site / v.split("#")[0].split("?")[0]).exists():
        bad.append(v)
print(f"checked {n} relative links, {len(bad)} broken")
for b in bad: print("BROKEN", b)
sys.exit(1 if bad else 0)
