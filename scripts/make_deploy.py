"""Package site/dist into a deployable folder.

Usage: python3 -I make_deploy.py <dist_dir> <out_dir> <content_dir> [--base /windtech]
- copies the built pages plus only the images/PDFs they reference
- writes _redirects (old windtech.es URLs -> new) unless --base is given
- with --base, rewrites root-relative links for hosting in a subfolder (GitHub Pages)
"""
import html, json, re, shutil, sys
from pathlib import Path

dist, out, content = map(Path, sys.argv[1:4])
base = sys.argv[sys.argv.index("--base") + 1].rstrip("/") if "--base" in sys.argv else ""
if out.exists():
    shutil.rmtree(out)
refs = set()
for f in dist.rglob("*"):
    rel = f.relative_to(dist)
    if f.is_file() and not str(rel).startswith(("images/", "img/")):
        d = out / rel; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(f, d)
        if f.suffix == ".html":
            refs.update(re.findall(r'(/(?:images|img)/[^"\s,)\]<]+)', html.unescape(f.read_text(encoding="utf-8"))))
for r in refs:
    s = dist / r.lstrip("/")
    if s.is_file():
        d = out / r.lstrip("/"); d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(s, d)
if base:
    (out / ".nojekyll").touch()
    rx = re.compile(r'(["\'(\s,=]|&quot;)/((?:en|es|fr|img|images|_astro|brand)/|favicon\.svg)')
    for f in list(out.rglob("*.html")) + list(out.rglob("*.css")):
        s = f.read_text(encoding="utf-8")
        s2 = rx.sub(lambda m: m.group(1) + base + "/" + m.group(2), s)
        s2 = s2.replace("url=/en/", f"url={base}/en/").replace('href="/index.html"', f'href="{base}/en/"')
        if s2 != s:
            f.write_text(s2, encoding="utf-8")
else:
    red = json.load(open(content / "redirects.json"))
    lines = [f"{o}  {n}  301" for o, n in red.items() if o != n and not n.startswith(o)] + ["/  /en/  302"]
    (out / "_redirects").write_text("\n".join(lines) + "\n")
files = [f for f in out.rglob("*") if f.is_file()]
print(f"{out}: {len(files)} files, {sum(f.stat().st_size for f in files) / 1e6:.0f} MB")
