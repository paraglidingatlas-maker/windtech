"""Download every image referenced by the extracted content.

Usage: python3 -I download_images.py <content_dir> <public_dir>
Also fetches high-res gallery photos for current models and the homepage banner set.
"""
import json, sys, threading, queue, time
from pathlib import Path
import requests

CONTENT, PUBLIC = Path(sys.argv[1]), Path(sys.argv[2])
paths = set(l.strip() for l in (CONTENT / "images.txt").read_text().splitlines() if l.strip())
for f in (CONTENT / "products").glob("*.json"):
    p = json.loads(f.read_text())
    if p["status"] == "current":
        paths.update(g["hr"] for g in p["media"].get("gallery", []) if g.get("hr"))
paths.update(f"/images/index/{i:02d}.jpg" for i in range(1, 24))
# manual / brochure PDFs, so downloads keep working once the old server is gone
for f in (CONTENT / "products").glob("*.json"):
    p = json.loads(f.read_text())
    for k in ("manual", "brochure"):
        if (p["media"].get(k) or {}).get("pdf"):
            paths.add(p["media"][k]["pdf"])

S = requests.Session(); S.headers["User-Agent"] = "Mozilla/5.0 (site-migration)"
q, missing, lock = queue.Queue(), [], threading.Lock()
for p in sorted(paths):
    q.put(p)

def work():
    while True:
        try:
            p = q.get_nowait()
        except queue.Empty:
            return
        out = PUBLIC / p.lstrip("/")
        if out.exists() and out.stat().st_size > 0:
            continue
        for attempt in range(3):
            try:
                r = S.get("https://www.windtech.es" + p, timeout=30); break
            except requests.RequestException:
                time.sleep(2 ** attempt)
        else:
            with lock: missing.append((p, "network")); continue
        if r.status_code != 200 or not r.headers.get("content-type", "").startswith(("image", "application/pdf")):
            with lock: missing.append((p, r.status_code)); continue
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_bytes(r.content)

ts = [threading.Thread(target=work) for _ in range(8)]
[t.start() for t in ts]; [t.join() for t in ts]
(CONTENT / "images-missing.txt").write_text("".join(f"{p}\t{c}\n" for p, c in sorted(missing)))
print(f"requested {len(paths)}  missing {len(missing)}")
