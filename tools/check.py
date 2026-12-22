"""Checks built site: JSON-LD parses, internal links/images exist, one H1 per page."""
import re, json, pathlib
root = pathlib.Path(__file__).resolve().parent.parent / "site"
bad = 0
for f in root.rglob("*.html"):
    s = f.read_text(encoding="utf-8")
    for m in re.findall(r'<script type="application/ld\+json">(.*?)</script>', s, re.S):
        json.loads(m)
    for h in re.findall(r'href="(/[^"#?]*)', s):
        p = root / h.lstrip("/")
        if not (p.is_file() or (p / "index.html").is_file()):
            print("BROKEN", f.relative_to(root), h); bad += 1
    for h in re.findall(r'(/img/[^" ,]+)', s):
        if not (root / h.lstrip("/")).is_file():
            print("MISSING IMG", h); bad += 1
    if s.count("<h1") != 1:
        print("H1 count", f, s.count("<h1"))
print("pages:", len(list(root.rglob("*.html"))), "problems:", bad)
