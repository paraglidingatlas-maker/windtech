"""Turn the mirrored windtech.es HTML into structured JSON content.

Usage: python3 -I extract.py <raw_dir> <content_out_dir>

Output (all text kept per language: en / es / fr):
  products/<slug>.json   one file per model (current + past)
  news/<id>.json         one file per news post, id = YYYY-NN
  pages/<key>.json       about, team, successes, press, contact, dealers, links
  shared.json            quality control, warranty, package contents, options, footer, social
  index.json             product ordering/categories, news list, page list
  redirects.json         old URL -> new URL (for launch)
  images.txt             every image path referenced (for download)
"""
import json, re, sys
from pathlib import Path
from urllib.parse import urljoin, urlparse

from bs4 import BeautifulSoup, NavigableString, Tag
from markdownify import MarkdownConverter

RAW = Path(sys.argv[1])
OUT = Path(sys.argv[2])
LANGS = ("en", "es", "fr")
BASE = "https://www.windtech.es"
IMAGES = set()
REDIRECTS = {}

# --------------------------------------------------------------------------- helpers

def soup_of(path):
    return BeautifulSoup(path.read_text(encoding="utf-8", errors="replace"), "lxml")


def ws(s):
    return re.sub(r"\s+", " ", s or "").strip()


def new_slug(old):
    return old.replace("_", "-").lower()


def display_name(old_slug):
    special = {
        "windsos": "WindSOS", "windsos_cube": "WindSOS Cube", "windsos_ultralite": "WindSOS Ultralite",
        "windsos_drive": "WindSOS Drive", "ru-bi": "Ru-Bi", "ru-bi-2": "Ru-Bi-2", "ru-bi-3": "Ru-Bi-3",
        "mad_max-2": "Mad Max-2", "honey_pw": "Honey PW", "zephyr_pw": "Zephyr PW",
        "kinetik_fr": "Kinetik FR", "kinetik_fr-2": "Kinetik FR-2", "kinetikplus": "Kinetik Plus",
        "zenith_evolution": "Zenith Evolution", "quarx2": "Quarx 2",
    }
    if old_slug in special:
        return special[old_slug]
    return "-".join(p.capitalize() for p in old_slug.replace("_", " ").split("-"))


def abs_path(page_url, ref):
    """Resolve a reference found on page_url to a root-relative path."""
    return re.sub(r"/+", "/", urlparse(urljoin(page_url, ref.strip())).path)


def img(page_url, src):
    if not src:
        return None
    p = abs_path(page_url, src)
    IMAGES.add(p)
    return p


def map_url(lang, old_path):
    """Map an old root-relative URL to the new site's URL scheme."""
    m = re.match(r"^/(en|es|fr)/(.*)$", old_path)
    if not m:
        return old_path
    lang, rest = m.groups()
    rest = re.sub(r"index\.html$", "", rest)
    if rest in ("", "map.html"):
        return f"/{lang}/"
    if m2 := re.match(r"^products/([^/]+)/review_(\d+)\.html$", rest):
        return f"/{lang}/products/{new_slug(m2[1])}/#reviews"
    if m2 := re.match(r"^products/([^/]+)/$", rest):
        return f"/{lang}/products/{new_slug(m2[1])}/"
    if rest == "products/":
        return f"/{lang}/products/"
    if m2 := re.match(r"^news/(\d{4})/(\d+)\.html$", rest):
        return f"/{lang}/news/{m2[1]}-{int(m2[2]):02d}/"
    if m2 := re.match(r"^news/(\d{4})/$", rest):
        return f"/{lang}/news/?year={m2[1]}"
    if rest == "news/":
        return f"/{lang}/news/"
    pages = {"about/": "about/", "about/staff.html": "about/team/", "about/successes.html": "about/successes/",
             "about/press.html": "about/press/", "about/contact.html": "contact/", "dealers/": "dealers/",
             "links/": "links/", "links/index_all.html": "links/"}
    if rest in pages:
        return f"/{lang}/{pages[rest]}"
    if re.match(r"^links/\d+\.html$", rest):
        return f"/{lang}/links/"
    return f"/{lang}/"


def strip_noise(root):
    for t in root.find_all(["script", "style", "noscript"]):
        t.decompose()
    for t in root.find_all(class_="sticky-sidebar"):
        t.decompose()
    # Raw PHP that the server sends unexecuted shows up as text / processing instructions
    for t in root.find_all(string=lambda s: s and "<?php" in s):
        t.extract()


def lines(el):
    """Visual lines of text inside an element (br / block boundaries split lines)."""
    el = BeautifulSoup(str(el), "lxml")
    strip_noise(el)
    for t in el.find_all(string=True):
        if isinstance(t, NavigableString) and t.parent.name not in ("script", "style"):
            t.replace_with(re.sub(r"\s+", " ", t))
    for br in el.find_all("br"):
        br.replace_with("\n")
    for tag in el.find_all(["p", "li", "tr", "td", "div", "h1", "h2", "h3", "h4", "table", "ol", "ul"]):
        tag.insert_after("\n")
    out = []
    for ln in el.get_text().split("\n"):
        ln = ws(ln)
        if ln:
            out.append(ln)
    return out


def to_markdown(el, page_url, lang):
    """Clean an old content fragment and convert it to Markdown."""
    el = BeautifulSoup(str(el), "lxml")
    for s in el.find_all("script"):
        code = s.get_text()
        if m := re.search(r"theYear\s*-\s*(\d{4})", code):
            s.replace_with(f"{{{{years_since_{m[1]}}}}}")
        else:
            s.decompose()
    strip_noise(el)
    for t in el.find_all(string=True):
        if isinstance(t, NavigableString):
            t.replace_with(re.sub(r"\s+", " ", t))
    for f in el.find_all("iframe"):
        src = f.get("src", "")
        if m := re.search(r"youtube(?:-nocookie)?\.com/embed/([\w-]+)", src):
            f.replace_with(BeautifulSoup(f"<p>{{{{youtube:{m[1]}}}}}</p>", "lxml").p)
        elif m := re.search(r"player\.vimeo\.com/video/(\d+)", src):
            f.replace_with(BeautifulSoup(f"<p>{{{{vimeo:{m[1]}}}}}</p>", "lxml").p)
        else:
            f.decompose()
    for i in el.find_all("img"):
        src = img(page_url, i.get("src"))
        if not src or "/icons/" in src or src.endswith(".gif") and int(i.get("width") or 99) < 40:
            i.decompose()
            continue
        i.attrs = {"src": src, "alt": i.get("alt", "")}
    for a in el.find_all("a"):
        href = (a.get("href") or "").strip()
        if not href or href.startswith(("#", "javascript:")):
            a.unwrap(); continue
        if href.startswith("mailto:") or re.match(r"^https?://", href) and "windtech.es" not in href:
            a.attrs = {"href": href}; continue
        p = abs_path(page_url, href)
        if p.startswith("/images/") or p.lower().endswith((".pdf", ".jpg", ".png", ".zip")):
            if p.startswith("/images/"):
                IMAGES.add(p)
            a.attrs = {"href": p}
        else:
            a.attrs = {"href": map_url(lang, p)}
    for s in el.find_all("span", class_="text_black"):
        s.name = "strong"
    for t in el.find_all(["span", "font", "csobj", "csimport", "center"]):
        t.unwrap()
    for s in el.find_all(["strong", "b"]):
        txt = ws(s.get_text())
        if txt in ("", ">", "&gt;", "›", "»") and not s.find("img"):
            s.decompose() if txt else s.unwrap()
        elif not txt:
            s.unwrap()
    for t in el.find_all(["table", "tbody", "tr"]):
        t.unwrap()
    for t in el.find_all(["td", "div"]):
        t.name = "p"
    # a block whose only content is bold text reads as a sub-heading
    for blk in el.find_all("p"):
        kids = [k for k in blk.contents if not (isinstance(k, NavigableString) and not k.strip()) and getattr(k, "name", None) != "br"]
        if len(kids) == 1 and getattr(kids[0], "name", None) in ("strong", "b") and len(ws(kids[0].get_text())) < 90 \
                and not kids[0].find("img"):
            blk.name = "h3"; kids[0].unwrap()
    for br in el.find_all("br"):
        br.replace_with(NavigableString("\u2028"))
    md = MarkdownConverter(heading_style="ATX", bullets="-").convert_soup(el)
    md = md.replace("\r", "").replace("\u00a0", " ")
    md = re.sub(r"(?:[ \t]*\u2028[ \t]*){2,}", "\n\n", md)
    md = re.sub(r"[ \t]*\u2028[ \t]*", "\n", md)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n[ \t]+(?=[^\s\-*\d])", "\n", md)
    md = re.sub(r"^\s*(?:>|&gt;)\s*(?=\[)", "", md, flags=re.M)
    md = re.sub(r"\{\{([^}]*)\}\}", lambda m: "{{" + m[1].replace("\\_", "_") + "}}", md)
    md = re.sub(r"^(?:>|&gt;)\s+", "- ", md, flags=re.M)   # old "> item" bullets
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip()


def slideshow(html, page_url):
    m = re.search(r"var data\s*=\s*\{(.*?)\};.*?hu:\s*'([^']+)'", html, re.S)
    if not m:
        return []
    files = re.findall(r"'([^']+\.(?:jpg|png))'", m[1])
    return [img(page_url, m[2] + f) for f in files]


def content_column(soup):
    """Main content <td> of a standard page (the 440px column)."""
    for td in soup.find_all("td", class_="text_10"):
        if td.find("table", attrs={"width": "440"}) or td.find("table", attrs={"width": "431"}):
            return td
    return None


# --------------------------------------------------------------------------- shared parts

def extract_shared():
    shared = {}
    for lang in LANGS:
        d = {}
        for key in ("quality", "quality-parachutes", "warranty", "package", "package-bi", "options", "footer"):
            f = RAW / lang / "parts" / f"{key}.html"
            if f.exists():
                d[key] = to_markdown(soup_of(f).body or soup_of(f), f"{BASE}/{lang}/parts/{key}.html", lang)
        shared[lang] = d
    social_html = (RAW / "en/parts/social.html").read_text(encoding="utf-8", errors="replace")
    social = {}
    for href in re.findall(r'href="(https?://[^"]+)"', social_html):
        for net in ("facebook", "instagram", "youtube", "twitter", "vimeo", "tiktok"):
            if net in href:
                social[net] = href
    footer = " ".join(lines(soup_of(RAW / "en/parts/footer.html")))
    shared["company"] = {
        "name": "Windtech Paragliders",
        "legalName": "Nortec, S.L.",
        "address": "C/ Francisco Rodríguez, 7, 33201 Gijón, Asturias, Spain",
        "poBox": "PO Box 269, 33200 Gijón",
        "phone": "+34 985 357 696",
        "email": "info@windtech.es",
        "founded": 1995,
        "social": social,
        "footerSource": footer,
    }
    return shared


# --------------------------------------------------------------------------- products

SECTION_RE = re.compile(r'<a id="(\w+)" name="\1"></a>')


def product_range():
    """Current lineup (order + category + card text) from each language's products index."""
    current = {}
    for lang in LANGS:
        f = RAW / lang / "products/index.html"
        url = f"{BASE}/{lang}/products/index.html"
        s = soup_of(f)
        # Category headings in the sidebar give category order + membership
        side = s.find("div", class_="sticky-sidebar")
        cat_of = {}
        order = []
        cats = []
        if side:
            cat = None
            for el in side.find_all(["h1", "a"]):
                if el.name == "h1":
                    cat = ws(el.get_text()); cats.append(cat)
                else:
                    old = abs_path(url, el["href"]).split("/")[3]
                    cat_of[old] = len(cats) - 1
                    order.append(old)
        for td in s.find_all("td", class_="frame_icon"):
            a = td.find("a")
            if not a:
                continue
            old = abs_path(url, a["href"]).split("/")[3]
            info = td.find_next_sibling("td")
            card_lines = lines(info)
            head = card_lines[0] if card_lines else ""
            cls = ws(head.split(">", 1)[1]) if ">" in head else ""
            blurb = next((l for l in card_lines[1:] if not l.startswith(">")), "")
            c = current.setdefault(old, {"order": order.index(old) if old in order else 99,
                                         "categoryIndex": cat_of.get(old, 0), "i18n": {}})
            c["card"] = img(url, td.find("img")["src"])
            c["i18n"][lang] = {"categoryLabel": cats[cat_of.get(old, 0)] if cats else "", "class": cls, "blurb": blurb}
    return current


def parse_table_rows(table):
    rows = []
    for tr in table.find_all("tr", recursive=False) or table.find_all("tr"):
        cells = []
        for td in tr.find_all("td", recursive=False):
            unit_el = td.find(class_="text_10_a")
            unit = ws(unit_el.get_text()).strip("()") if unit_el else ""
            if unit_el:
                unit_el.extract()
            cells.append({"text": " / ".join(lines(td)), "unit": unit})
        if any(c["text"] for c in cells):
            rows.append(cells)
    return rows


def extract_product(lang, old, html, url):
    chunks = {}
    pieces = SECTION_RE.split(html)
    head_html = pieces[0]
    for i in range(1, len(pieces) - 1, 2):
        chunks[pieces[i]] = pieces[i + 1]
    d = {"sections": list(chunks.keys())}
    media = {"slides": slideshow(head_html, url)}

    # ---- intro / features
    if "intro" in chunks:
        s = BeautifulSoup(chunks["intro"], "lxml")
        crumb = s.find("td", class_="text_14")
        d["crumb"] = ws(crumb.get_text()) if crumb else ""
        strip_noise(s)
        tag = s.find("td", class_="lines_10")
        d["tagline"] = ws(tag.get_text()) if tag else ""
        desc, chars = [], []
        for td in s.find_all("td", class_="text_10"):
            if td.find("td", class_="text_10"):
                continue  # only leaf text cells
            for ln in lines(td):
                if ln.startswith(">"):
                    chars.append(ws(ln[1:]))
                elif chars and not desc_like(ln):
                    chars[-1] += " " + ln
                else:
                    desc.append(ln)
        d["description"] = [p for p in desc if p != d["tagline"]]
        d["characteristics"] = chars
        for i in s.find_all("img"):
            if "planform" in (i.get("src") or ""):
                media["planform"] = img(url, i["src"])
        d["package"] = "package-bi" if "package-bi.html" in chunks["intro"] else ("package" if "package.html" in chunks["intro"] else None)

    # ---- technical data
    if "tech" in chunks:
        s = BeautifulSoup(chunks["tech"], "lxml")
        strip_noise(s)
        specs, construction, extra = None, [], []
        for t in s.find_all("table"):
            if t.find("table") or not t.find("td", class_="table_10"):
                continue
            rows = parse_table_rows(t)
            if not rows:
                continue
            labelled = sum(1 for r in rows[1:] if r[0]["text"]) >= max(1, (len(rows) - 1) // 2)
            colon = sum(1 for r in rows if r[0]["text"].rstrip().endswith(":")) > len(rows) // 2
            if colon:
                construction.extend({"label": r[0]["text"].rstrip(": "), "value": r[1]["text"]} for r in rows if len(r) >= 2)
                continue
            if not labelled:
                extra.append({"header": [c["text"] for c in rows[0]],
                              "rows": [[c["text"] for c in r] for r in rows[1:]]})
            elif specs is None and len(rows) >= 3:
                header = rows[0]
                specs = {
                    "sizeLabel": header[0]["text"],
                    "sizes": [c["text"] for c in header[1:]],
                    "rows": [{"label": r[0]["text"], "unit": r[0]["unit"], "values": [c["text"] for c in r[1:]]} for r in rows[1:]],
                }
            elif max(len(r) for r in rows) <= 2:
                for r in rows:
                    if len(r) == 2:
                        construction.append({"label": r[0]["text"].rstrip(":"), "value": r[1]["text"]})
        d["extraTables"] = extra
        headings = [ws(x.get_text()) for x in s.select("span.text_black span.text_11")]
        d["specs"] = specs
        d["construction"] = construction
        box = s.find("td", class_="box")
        d["certification"] = " ".join(lines(box)) if box else ""
        d["techHeadings"] = headings

    # ---- colours
    if "col" in chunks:
        s = BeautifulSoup(chunks["col"], "lxml")
        for c in s.find_all("csobj"):
            if "options" in c.get("csref", ""):
                c.decompose()
        strip_noise(s)
        intro = s.find("td", class_="lines_10")
        d["coloursIntro"] = ws(intro.get_text()) if intro else ""
        media["colours"] = [img(url, i["src"]) for i in s.find_all("img") if "/topics/" not in i["src"] and "/icons/" not in i["src"]]
        names = []
        for td in s.find_all("td", class_="text_10"):
            t = ws(td.get_text())
            if t and t != d["coloursIntro"] and len(t) < 40:
                names.append(t)
        d["colourNames"] = names

    # ---- reviews
    if "reviews" in chunks:
        s = BeautifulSoup(chunks["reviews"], "lxml")
        strip_noise(s)
        reviews = []
        for a in s.find_all("a", href=re.compile(r"review_\d+\.html")):
            if not a.find("img"):
                continue
            block = a.find_parent("table")
            title_el = block.find("td", class_="lines_10")
            excerpt_td = a.find_parent("td").find_next_sibling("td")
            ex = [l for l in lines(excerpt_td) if not l.startswith(">")] if excerpt_td else []
            rpath = abs_path(url, a["href"])
            rfile = RAW / rpath.lstrip("/")
            body = ""
            if rfile.exists():
                rs = soup_of(rfile)
                col = content_column(rs)
                if col:
                    body = to_markdown(col, BASE + rpath, lang)
            reviews.append({"id": re.search(r"review_(\d+)", a["href"])[1],
                            "title": ws(title_el.get_text()) if title_el else "",
                            "image": img(url, a.find("img")["src"]),
                            "excerpt": " ".join(ex), "body": body})
            REDIRECTS[rpath] = map_url(lang, rpath)
        d["reviews"] = reviews

    # ---- photos
    if "photos" in chunks:
        s = BeautifulSoup(chunks["photos"], "lxml")
        gallery = []
        for td in s.find_all("td", class_="slide"):
            a, i = td.find("a"), td.find("img")
            if not i:
                continue
            lr = abs_path(url, i["src"])
            base = re.sub(r"_(lr|mr|hr)\.(jpg|png)$", "", lr)
            ext = lr.rsplit(".", 1)[-1]
            item = {"lr": img(url, i["src"]), "mr": img(url, a["href"]) if a else None,
                    "hr": f"{base}_hr.{ext}" if (base + "_hr") in chunks["photos"] or "_hr." in chunks["photos"] else None}
            gallery.append(item)
        media["gallery"] = gallery

    # ---- videos (anywhere on the page)
    vids = []
    for m in re.finditer(r'(?:youtube(?:-nocookie)?\.com/embed/|youtu\.be/|youtube\.com/watch\?v=)([\w-]{6,})', html):
        if m[1] not in vids:
            vids.append(m[1])
    media["youtube"] = vids
    media["vimeo"] = sorted(set(re.findall(r"player\.vimeo\.com/video/(\d+)", html)))

    # ---- manual / brochure
    for key in ("manual", "brochure"):
        if key in chunks:
            s = BeautifulSoup(chunks[key], "lxml")
            strip_noise(s)
            cover = next((i["src"] for i in s.find_all("img") if "/icons/" not in i["src"]), None)
            pdf = next((a["href"] for a in s.find_all("a", href=True) if a["href"].lower().endswith(".pdf")), None)
            names = re.findall(r"[\w.-]+\.pdf", chunks[key])
            media[key] = {"cover": img(url, cover) if cover else None,
                          "pdf": abs_path(url, pdf) if pdf else None,
                          "file": names[0] if names else None,
                          "available": bool(pdf)}

    # ---- quality / warranty
    if "quality" in chunks:
        d["quality"] = "quality-parachutes" if "quality-parachutes" in chunks["quality"] else "quality"
    if "warranty" in chunks:
        d["warranty"] = "warranty"
    return d, media


def desc_like(ln):
    return len(ln) > 60 and ln[0].isupper()


def guess_category(tagline, current_cat=None):
    t = (tagline or "").lower()
    if current_cat is not None:
        return ["paragliders", "paramotor", "reserves"][min(current_cat, 2)]
    if "reserve" in t or "parachute" in t or "rescue" in t:
        return "reserves"
    if "paramotor" in t or "ppg" in t or "motor" in t or "trike" in t:
        return "paramotor"
    if "kite" in t and "parakite" not in t:
        return "kites"
    return "paragliders"


def discipline(tagline):
    t = (tagline or "").lower()
    for key, words in (("tandem", ("tandem", "biplace")), ("acro", ("acro", "freestyle")),
                       ("speedflying", ("speedflying", "speed", "parakite")), ("paramotor", ("paramotor", "ppg", "motor", "trike")),
                       ("reserve", ("reserve", "parachute")), ("competition", ("competition", "high performance")),
                       ("mountain", ("mountain", "hike", "light")), ("school", ("school", "beginner", "entry"))):
        if any(w in t for w in words):
            return key
    return "free-flight"


def extract_products():
    current = product_range()
    products = {}
    for lang in LANGS:
        for f in sorted((RAW / lang / "products").glob("*/index.html")):
            old = f.parent.name
            url = f"{BASE}/{lang}/products/{old}/index.html"
            html = f.read_text(encoding="utf-8", errors="replace")
            d, media = extract_product(lang, old, html, url)
            p = products.setdefault(old, {"slug": new_slug(old), "oldSlug": old, "name": display_name(old), "i18n": {}, "media": media})
            p["i18n"][lang] = d
            REDIRECTS[f"/{lang}/products/{old}/index.html"] = f"/{lang}/products/{new_slug(old)}/"
            REDIRECTS[f"/{lang}/products/{old}/"] = f"/{lang}/products/{new_slug(old)}/"
    for old, p in products.items():
        c = current.get(old)
        tag_en = p["i18n"].get("en", {}).get("tagline", "")
        p["status"] = "current" if c else "past"
        p["category"] = guess_category(tag_en, c["categoryIndex"] if c else None)
        p["discipline"] = discipline(tag_en)
        p["order"] = c["order"] if c else 999
        if c:
            p["media"]["card"] = c["card"]
            for lang, card in c["i18n"].items():
                p["i18n"].setdefault(lang, {}).update(card)
    return products


# --------------------------------------------------------------------------- news

DATE_RE = re.compile(r"(\d{1,2})[-/.](\d{1,2})[-/.](\d{2,4})")


def year_index(lang, year):
    """icon + excerpt per post from the year listing page."""
    f = RAW / lang / "news" / str(year) / "index.html"
    out = {}
    if not f.exists():
        return out
    url = f"{BASE}/{lang}/news/{year}/index.html"
    s = soup_of(f)
    for td in s.find_all("td", class_="frame_icon"):
        a = td.find("a", href=True)
        if not a or not re.match(r"^\d+\.html$", a["href"]):
            continue
        info = td.find_next_sibling("td")
        ls = lines(info) if info else []
        out[a["href"]] = {"icon": img(url, td.find("img")["src"]) if td.find("img") else None,
                          "listTitle": ls[0] if ls else "",
                          "excerpt": " ".join(l for l in ls[1:] if not l.startswith(">"))}
    return out


def extract_news():
    news = {}
    for lang in LANGS:
        for ydir in sorted((RAW / lang / "news").glob("[0-9][0-9][0-9][0-9]")):
            year = int(ydir.name)
            idx = year_index(lang, year)
            for f in sorted(ydir.glob("[0-9]*.html"), key=lambda p: int(p.stem)):
                n = int(f.stem)
                nid = f"{year}-{n:02d}"
                url = f"{BASE}/{lang}/news/{year}/{f.name}"
                s = soup_of(f)
                col = content_column(s)
                title, date = "", None
                if col:
                    first = col.find("td", class_="lines_10")
                    head = ws(first.get_text()) if first else ""
                    if m := DATE_RE.match(head):
                        dd, mm, yy = m.groups()
                        yy = int(yy) + (2000 if len(yy) == 2 else 0)
                        date = f"{yy:04d}-{int(mm):02d}-{int(dd):02d}"
                        title = ws(head[m.end():].lstrip(" >-–"))
                    else:
                        title = head
                    if first:
                        first.find_parent("table").decompose()
                    body = to_markdown(col, url, lang)
                else:
                    body = ""
                meta = idx.get(f.name, {})
                if not title:
                    title = re.sub(r"^.*?>\s*", "", meta.get("listTitle", ""))
                item = news.setdefault(nid, {"id": nid, "year": year, "n": n, "date": None, "icon": None, "i18n": {}})
                item["date"] = item["date"] or date
                item["icon"] = item["icon"] or meta.get("icon")
                item["i18n"][lang] = {"title": title, "excerpt": meta.get("excerpt", ""), "body": body}
                REDIRECTS[f"/{lang}/news/{year}/{f.name}"] = f"/{lang}/news/{nid}/"
            REDIRECTS[f"/{lang}/news/{year}/index.html"] = f"/{lang}/news/?year={year}"
            REDIRECTS[f"/{lang}/news/{year}/"] = f"/{lang}/news/?year={year}"
    for item in news.values():
        if not item["date"]:
            item["date"] = f"{item['year']}-01-01"
            item["dateApprox"] = True
    return news


# --------------------------------------------------------------------------- pages

PAGES = {"about": "about/index.html", "team": "about/staff.html", "successes": "about/successes.html",
         "press": "about/press.html", "contact": "about/contact.html", "dealers": "dealers/index.html",
         "links": "links/index_all.html"}


def extract_pages():
    pages = {}
    for key, rel in PAGES.items():
        page = {"key": key, "i18n": {}, "media": {}}
        for lang in LANGS:
            f = RAW / lang / rel
            if not f.exists():
                continue
            url = f"{BASE}/{lang}/{rel}"
            html = f.read_text(encoding="utf-8", errors="replace")
            s = soup_of(f)
            page["media"]["slides"] = page["media"].get("slides") or slideshow(html, url)
            for form in s.find_all("form"):
                page["i18n"].setdefault(lang, {})["formFields"] = [
                    {"name": i.get("name"), "type": i.name if i.name != "input" else i.get("type", "text")}
                    for i in form.find_all(["input", "textarea", "select"]) if i.get("name")]
                form.decompose()
            crumb = s.find("td", class_="text_14")
            col = content_column(s)
            if col is None:  # fall back to widest text cell
                cands = [td for td in s.find_all("td", class_="text_10")]
                col = max(cands, key=lambda t: len(t.get_text())) if cands else s.body
            page["i18n"].setdefault(lang, {}).update({
                "title": ws(crumb.get_text()) if crumb else key,
                "body": to_markdown(col, url, lang)})
            REDIRECTS[f"/{lang}/{rel}"] = map_url(lang, f"/{lang}/{rel}")
        pages[key] = page
    for lang in LANGS:
        for f in (RAW / lang / "links").glob("*.html"):
            REDIRECTS[f"/{lang}/links/{f.name}"] = f"/{lang}/links/"
        REDIRECTS[f"/{lang}/index.html"] = f"/{lang}/"
        REDIRECTS[f"/{lang}/map.html"] = f"/{lang}/"
        REDIRECTS[f"/{lang}/products/index.html"] = f"/{lang}/products/"
        REDIRECTS[f"/{lang}/news/index.html"] = f"/{lang}/news/"
    return pages


def extract_home():
    home = {"i18n": {}}
    for lang in LANGS:
        f = RAW / lang / "index.html"
        url = f"{BASE}/{lang}/index.html"
        html = f.read_text(encoding="utf-8", errors="replace")
        s = soup_of(f)
        home["slides"] = slideshow(html, url) or slideshow(
            (RAW.parent / "header.js").read_text() if (RAW.parent / "header.js").exists() else "", url)
        highlights = []
        for td in s.find_all("td", class_="frame_icon"):
            a = td.find("a", href=True)
            if a:
                highlights.append(map_url(lang, abs_path(url, a["href"])))
        home["i18n"][lang] = {"highlightNews": highlights,
                              "description": (s.find("meta", attrs={"name": "description"}) or {}).get("content", "")}
    return home


# --------------------------------------------------------------------------- main

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for sub in ("products", "news", "pages"):
        (OUT / sub).mkdir(exist_ok=True)
    shared = extract_shared()
    products = extract_products()
    news = extract_news()
    pages = extract_pages()
    home = extract_home()

    for p in products.values():
        (OUT / "products" / f"{p['slug']}.json").write_text(json.dumps(p, ensure_ascii=False, indent=2))
    for n in news.values():
        (OUT / "news" / f"{n['id']}.json").write_text(json.dumps(n, ensure_ascii=False, indent=2))
    for k, pg in pages.items():
        (OUT / "pages" / f"{k}.json").write_text(json.dumps(pg, ensure_ascii=False, indent=2))
    (OUT / "shared.json").write_text(json.dumps(shared, ensure_ascii=False, indent=2))
    (OUT / "home.json").write_text(json.dumps(home, ensure_ascii=False, indent=2))
    index = {
        "products": sorted(({"slug": p["slug"], "name": p["name"], "status": p["status"], "category": p["category"],
                             "discipline": p["discipline"], "order": p["order"]} for p in products.values()),
                           key=lambda x: (x["status"] != "current", x["order"], x["slug"])),
        "news": sorted((n["id"] for n in news.values()), reverse=True),
        "pages": list(pages.keys()),
    }
    (OUT / "index.json").write_text(json.dumps(index, ensure_ascii=False, indent=2))
    (OUT / "redirects.json").write_text(json.dumps(dict(sorted(REDIRECTS.items())), ensure_ascii=False, indent=2))
    (OUT / "images.txt").write_text("\n".join(sorted(i for i in IMAGES if i)) + "\n")
    print(f"products {len(products)} (current {sum(p['status']=='current' for p in products.values())}) | "
          f"news {len(news)} | pages {len(pages)} | redirects {len(REDIRECTS)} | images {len(IMAGES)}")


if __name__ == "__main__":
    main()
