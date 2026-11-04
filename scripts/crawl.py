"""Mirror every HTML page of windtech.es (en/es/fr) into a raw folder.

Usage: python3 -I crawl.py <raw_dir>
Follows relative .html links found in pages, staying inside /en/, /es/, /fr/.
"""
import re, sys, time, threading, queue
from pathlib import Path
from urllib.parse import urljoin, urlparse
import requests

BASE = "https://www.windtech.es"
RAW = Path(sys.argv[1])
LANGS = ("en", "es", "fr")
HREF = re.compile(r'''(?:href|src)\s*=\s*["']([^"'#?]+\.html)''', re.I)
S = requests.Session()
S.headers["User-Agent"] = "Mozilla/5.0 (site-migration crawler)"

seen, lock, q = set(), threading.Lock(), queue.Queue()
fails = []

def enqueue(url):
    p = urlparse(url)
    if p.netloc not in ("www.windtech.es", "windtech.es"):
        return
    path = re.sub(r"/+", "/", p.path)
    parts = path.strip("/").split("/")
    if not parts or parts[0] not in LANGS:
        return
    with lock:
        if path in seen:
            return
        seen.add(path)
    q.put(path)

def worker():
    while True:
        path = q.get()
        try:
            out = RAW / path.lstrip("/")
            if out.exists():
                html = out.read_text(encoding="utf-8", errors="replace")
            else:
                for attempt in range(3):
                    try:
                        r = S.get(BASE + path, timeout=30)
                        break
                    except requests.RequestException:
                        time.sleep(2 ** attempt)
                else:
                    fails.append((path, "network")); continue
                if r.status_code != 200:
                    fails.append((path, r.status_code)); continue
                html = r.content.decode("utf-8", errors="replace")
                out.parent.mkdir(parents=True, exist_ok=True)
                out.write_text(html, encoding="utf-8")
                time.sleep(0.15)
            for href in HREF.findall(html):
                if href.startswith(("mailto:", "javascript:")):
                    continue
                enqueue(urljoin(BASE + path, href))
        finally:
            q.task_done()

for lang in LANGS:
    for start in ("index.html", "map.html", "parts/quality.html", "parts/warranty.html",
                  "parts/footer.html", "parts/package.html", "parts/package-bi.html",
                  "parts/options.html", "parts/menu_top.html"):
        enqueue(f"{BASE}/{lang}/{start}")
for _ in range(6):
    threading.Thread(target=worker, daemon=True).start()
q.join()
print(f"pages: {len(seen) - len(fails)}  failed: {len(fails)}")
for f in fails[:40]:
    print("  FAIL", f)
