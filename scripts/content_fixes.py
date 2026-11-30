"""Corrections to the extracted content. Run after extract.py; safe to run repeatedly.

Usage: python3 -I content_fixes.py <content_dir>
"""
import json, re, sys
from pathlib import Path

ROOT = Path(sys.argv[1])
# (regex, replacement) applied to every string in every content file
FIXES = [
    (r"\bprojected spam\b", "projected span"),
    (r"\bprojected spam\b".replace("projected", "Projected"), "Projected span"),
    (r"\bpannels\b", "panels"),
    (r"\bcertificaton\b", "certification"),
    (r"\benhaced\b", "enhanced"),
    (r"Our wing for entry the Speedflying word\.", "Our wing for entering the world of speedflying."),
    (r"\bthese opciones\b", "these options"),
    (r"\bparalite wing\b", "parakite wing"),
    # old <video> embeds came through as empty links: restore a player
    (r"\[\]\((?:\.\./)*/?images/([^)\s]+\.mp4)\)", r'<video controls preload="metadata" src="/images/\1"></video>'),
    # press page: drop the "under construction" heading in every language
    (r"^#{1,4} *(?:under construction|page en construction|p[aá]gina en construcci[oó]n|en construcci[oó]n)\s*\n+", ""),
]
FIXES = [(re.compile(p, re.I | re.M) if "construct" in p else re.compile(p, re.M), r) for p, r in FIXES]

def fix(v, hits):
    if isinstance(v, str):
        for rx, rep in FIXES:
            v2 = rx.sub(rep, v)
            if v2 != v:
                hits[rx.pattern] = hits.get(rx.pattern, 0) + 1
                v = v2
        return v
    if isinstance(v, list):
        return [fix(x, hits) for x in v]
    if isinstance(v, dict):
        return {k: fix(x, hits) for k, x in v.items()}
    return v

hits, files = {}, 0
for f in ROOT.rglob("*.json"):
    data = json.loads(f.read_text())
    new = fix(data, hits)
    if new != data:
        f.write_text(json.dumps(new, ensure_ascii=False, indent=2)); files += 1
print(f"files changed: {files}")
for k, n in hits.items():
    print(f"  {n:4}  {k}")
