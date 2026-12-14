#!/usr/bin/env python3
"""Builds the Icaro 2000 homepage mock-ups (static HTML) from shared pieces.
Run: python3 build.py  (writes index.html, one-brand.html, hang-gliders.html, helmets.html)"""
from pathlib import Path

OUT = Path(__file__).parent
ON = ' class="on"'
LI = '<li><a href="#">{}</a></li>'
ARR = '<span class="arr">&rarr;</span>'
FB = "https://www.facebook.com/pages/Icaro-2000/191099984330995"
IG = "https://www.instagram.com/explore/tags/icaro2000/"

ICONS = {
    "shop": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M6 6h15l-1.5 9h-12z"/><path d="M6 6 5 3H2"/><circle cx="9" cy="20" r="1.3"/><circle cx="18" cy="20" r="1.3"/></svg>',
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 22s7-7 7-12a7 7 0 1 0-14 0c0 5 7 12 7 12z"/><circle cx="12" cy="10" r="2.5"/></svg>',
    "tool": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14.7 6.3a4 4 0 0 0-5.4 5.4L3 18l3 3 6.3-6.3a4 4 0 0 0 5.4-5.4l-2.5 2.5-2.4-.6-.6-2.4z"/></svg>',
    "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 4h11a3 3 0 0 1 3 3v13H7a3 3 0 0 1-3-3z"/><path d="M4 17a3 3 0 0 1 3-3h11"/></svg>',
    "school": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="m2 9 10-5 10 5-10 5z"/><path d="M6 11v5c3 2 9 2 12 0v-5"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 3 4 6v6c0 5 3.5 8 8 9 4.5-1 8-4 8-9V6z"/><path d="m9 12 2 2 4-4"/></svg>',
    "tag": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 12V4h8l10 10-8 8z"/><circle cx="7.5" cy="7.5" r="1.5"/></svg>',
    "refresh": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 1 1-3-6.7L21 8"/><path d="M21 3v5h-5"/></svg>',
}
FB_SVG = '<svg viewBox="0 0 24 24"><path d="M14 8h3V4h-3c-2.8 0-4 1.8-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.6-.6z"/></svg>'
IG_SVG = '<svg viewBox="0 0 24 24"><path d="M12 7.3A4.7 4.7 0 1 0 12 16.7 4.7 4.7 0 0 0 12 7.3zm0 7.7a3 3 0 1 1 0-6 3 3 0 0 1 0 6zm6-7.9a1.1 1.1 0 1 1-2.2 0 1.1 1.1 0 0 1 2.2 0zM12 3.6c2.7 0 3 0 4.1.1 2.7.1 4 1.4 4.1 4.1.1 1.1.1 1.4.1 4.1s0 3-.1 4.1c-.1 2.7-1.4 4-4.1 4.1-1.1.1-1.4.1-4.1.1s-3 0-4.1-.1c-2.7-.1-4-1.4-4.1-4.1C3.7 15 3.6 14.7 3.6 12s0-3 .1-4.1c.1-2.7 1.4-4 4.1-4.1 1.1-.1 1.4-.1 4.1-.1zM12 2c-2.7 0-3.1 0-4.2.1C4.2 2.2 2.2 4.2 2.1 7.8 2 8.9 2 9.3 2 12s0 3.1.1 4.2c.1 3.6 2.1 5.6 5.7 5.7 1.1.1 1.5.1 4.2.1s3.1 0 4.2-.1c3.6-.1 5.6-2.1 5.7-5.7.1-1.1.1-1.5.1-4.2s0-3.1-.1-4.2C21.8 4.2 19.8 2.2 16.2 2.1 15.1 2 14.7 2 12 2z"/></svg>'


def img(name, alt, w, h, cls="", eager=False):
    load = 'fetchpriority="high"' if eager else 'loading="lazy" decoding="async"'
    c = f' class="{cls}"' if cls else ""
    return f'<img src="img/{name}.jpg" alt="{alt}" width="{w}" height="{h}" {load}{c}>'


def head(title, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:ital,wdth,wght@0,62..125,300..900;1,62..125,300..900&family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="style.css">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 64 64'%3E%3Crect width='64' height='64' rx='14' fill='%231d3cff'/%3E%3Cpath d='M32 14 54 44 32 38 10 44z' fill='%23fff'/%3E%3C/svg%3E">
</head>
<body>
"""


def header(sub, nav, cta):
    links = "".join(f'<a href="{h}">{t}</a>' for t, h in nav)
    langs = "".join(f'<a href="#"{ON if l == "EN" else ""}>{l}</a>' for l in ["IT", "EN", "FR", "DE", "ES"])
    small = f"<small>{sub}</small>" if sub else ""
    return f"""<header class="hdr">
  <div class="wrap bar">
    <a class="wm" href="#top" aria-label="Icaro 2000 home"><b>ICARO</b><span>2000</span>{small}</a>
    <nav class="nav" aria-label="Main">{links}</nav>
    <div class="lang" aria-label="Language">{langs}</div>
    <a class="btn btn-blue btn-sm" href="#">{cta}</a>
    <button class="burger" aria-label="Menu" aria-expanded="false"><i></i></button>
  </div>
</header>
"""


def hero(image, alt, eyebrow, h1, sub, ctas, meta):
    btns = "".join(f'<a class="btn {c}" href="{h}">{t} {ARR}</a>' for t, h, c in ctas)
    return f"""<section class="hero" id="top">
  <div class="bg">{img(image, alt, 2000, 1125, eager=True)}</div>
  <div class="wrap inner">
    <span class="eyebrow" style="color:#fff">{eyebrow}</span>
    <h1 style="margin-top:18px">{h1}</h1>
    <p class="sub">{sub}</p>
    <div class="ctas">{btns}</div>
  </div>
  <div class="meta">{meta}</div>
  <div class="scrollcue" aria-hidden="true"></div>
</section>
"""


def stats(items):
    s = "".join(f'<div class="stat rv d{i % 4}"><b>{b}</b><span>{t}</span></div>' for i, (b, t) in enumerate(items))
    return f'<section class="stats"><div class="wrap">{s}</div></section>\n'


def card(image, tag, title, text, badge=None, link="See the glider"):
    b = f'<span class="badge">{badge}</span>' if badge else ""
    return f"""<a class="card rv" href="#">
  <div class="ph">{img(image, title, 900, 506)}</div>
  <div class="body">{b}<span class="tag">{tag}</span><h3>{title}</h3><p>{text}</p><span class="more">{link} {ARR}</span></div>
</a>"""


GLIDERS = [
    ("garda", "Competition · Open class", "Laminar", "The glider behind Icaro's world titles. Speed, elegance and a sail made 100% in Italy.", "World champion"),
    ("c-alto", "Advanced intermediate · Sport class 1", "Alto", "Designed by Manfred Ruhmer and Christian Ciech: lighter, easier to launch and land, DHV 2-3.", "New"),
    ("c-piuma", "Recreational", "Piuma 2025", "The fun glider. Light, forgiving and made for pure enjoyment on every flight.", None),
    ("c-pibi", "Tandem", "Pi-Bi", "Our new tandem glider for schools and pilots who love to share the sky.", None),
]

HELMETS = [
    ("h-free", "Paragliding · Hang gliding", "Air sports", "Nerv, Nero, Hero, Divo and more, several with dual certification for air and snow.", "See air helmets"),
    ("h-ski", "Ski · Snowboard", "Snow", "Certified helmets for the slopes, from the same workshop that protects world champions.", "See snow helmets"),
    ("h-sky", "Skydiving", "Sky Divo", "Built for freefall and certified to EN 966.", "See Sky Divo"),
    ("h-para", "Paramotor · Ultralight", "Motor & ultralight", "Solar X, Elmo TZ and Rollbar-Plus, with room for headsets and intercoms.", "See motor helmets"),
    ("h-carbon", "Full carbon", "Carbon X", "Our lightest shells, in jet and full-face versions, including Carbon X for water sports.", "See carbon helmets"),
    ("h-luge", "Street luge · Downhill · Skate", "Speed on land", "Eight models, some with dual certification, for the fastest sports on wheels.", "See land helmets"),
]


def sail_block():
    return """<div data-sail class="rv">
  <div class="sail">
    <svg viewBox="0 0 800 300" aria-label="Hang glider sail preview">
      <path d="M400 34 784 252Q600 226 400 204 200 226 16 252Z" fill="#fff" stroke="#c9cdd8" stroke-width="2"/>
      <path class="s1" d="M400 34 784 252 742 247 400 78 58 247 16 252Z" fill="#ff5a1f"/>
      <path class="s2" d="M400 112 636 236Q520 218 400 204 280 218 164 236Z" fill="#0a0f1e"/>
      <path d="M400 34V206M150 214 650 214" stroke="#8a90a0" stroke-width="2.5"/>
    </svg>
  </div>
  <div class="swatches" role="group" aria-label="Try colours">
    <button class="on" style="background:linear-gradient(135deg,#ff5a1f 50%,#0a0f1e 50%)" data-a="#ff5a1f" data-b="#0a0f1e" aria-label="Orange and black"></button>
    <button style="background:linear-gradient(135deg,#1d3cff 50%,#0bd3ff 50%)" data-a="#1d3cff" data-b="#0bd3ff" aria-label="Blue and cyan"></button>
    <button style="background:linear-gradient(135deg,#14924a 50%,#c6ff3d 50%)" data-a="#14924a" data-b="#c6ff3d" aria-label="Green and lime"></button>
    <button style="background:linear-gradient(135deg,#e0252e 50%,#1b1b1b 50%)" data-a="#e0252e" data-b="#1b1b1b" aria-label="Red and black"></button>
    <button style="background:linear-gradient(135deg,#ffd400 50%,#1d3cff 50%)" data-a="#ffd400" data-b="#1d3cff" aria-label="Yellow and blue"></button>
  </div>
</div>"""


def section_head(eyebrow, h2, lead, link=None):
    l = f'<a class="btn btn-ghost btn-sm" href="#">{link} {ARR}</a>' if link else ""
    return f"""<div class="sec-head"><div class="rv"><span class="eyebrow">{eyebrow}</span><h2>{h2}</h2></div><div class="rv d1"><p class="lead">{lead}</p>{('<div style="margin-top:20px">' + l + '</div>') if l else ''}</div></div>"""


def gliders_section(tint=False):
    cards = "".join(card(i, t, n, d, b) for i, t, n, d, b in GLIDERS)
    return f"""<section class="pad{' tint' if tint else ''}" id="gliders"><div class="wrap">
{section_head("Hang gliders", "Four wings. One obsession.", "From the world-title Laminar to the fun-first Piuma, every Icaro glider is designed by champions and built by hand in Laveno.", "All models, including MastR and RX bip")}
<div class="cards">{cards}</div>
</div></section>
"""


def helmets_section(dark=False, n=6, head=True):
    cards = "".join(card(i, t, ti, d, None, l) for i, t, ti, d, l in HELMETS[:n])
    h = section_head("Certified helmets", "Air, snow, water, land.", "Certified Icaro helmets for every sport where your head matters, designed and made in Italy.", "All helmets") if head else ""
    return f"""<section class="pad{' dark on-dark' if dark else ''}" id="helmets"><div class="wrap">
{h}
<div class="cards c3">{cards}</div>
</div></section>
"""


def champions_band(image="champions"):
    return f"""<section class="band">
  {img(image, "Icaro pilots on the world championship podium", 1400, 788)}
  <div class="wrap">
    <span class="eyebrow" style="color:#fff">Hall of fame</span>
    <blockquote style="margin-top:18px">10 world titles. 9 European titles. Built in one small Italian workshop.</blockquote>
    <cite>Manfred Ruhmer, Christian Ciech and Alex Ploner: world champions on Icaro gliders &middot; <a href="#" style="text-decoration:underline">Read the full hall of fame</a></cite>
  </div>
</section>
"""


def configurator_section():
    return f"""<section class="pad"><div class="wrap feature">
  {sail_block()}
  <div class="rv d1">
    <span class="eyebrow">Sail configurator</span>
    <h2>Your colours. Your glider.</h2>
    <p class="lead">Choose from our suggested colour combinations or design your own. Every sail is cut and sewn to order in our loft. Tap a colour to try it.</p>
    <div class="ctas"><a class="btn btn-blue" href="#">Open the configurator {ARR}</a><a class="btn btn-ghost" href="#">Price list</a></div>
  </div>
</div></section>
"""


def craft_section():
    return f"""<section class="pad tint"><div class="wrap feature rev">
  <div class="media rv">{img("sail-loft", "The Icaro sail loft in Laveno Mombello", 1000, 604)}</div>
  <div class="rv d1">
    <span class="eyebrow">Made in Italy since 1983</span>
    <h2>Every wing starts on our workshop floor.</h2>
    <p class="lead">Icaro 2000 designs, cuts, sews and tests in Laveno Mombello, on the shore of Lake Maggiore. No outsourcing: if it carries our name, we made it here.</p>
    <ul>
      <li>Sails in Dacron, RSQ Square, PXB05 or Technora ODL06</li>
      <li>Frames, fittings and carbon parts finished in-house</li>
      <li>Revisions and repairs by the people who built your glider</li>
    </ul>
    <div class="ctas"><a class="btn btn-ghost" href="#">Our story {ARR}</a></div>
  </div>
</div></section>
"""


def field_section():
    return f"""<section class="pad" id="field"><div class="wrap">
{section_head("Icaro landing field", "Land where we fly.", "30,000 m&sup2; of obstacle-free landing at the foot of Sasso del Ferro, with the Icaro Speed Bar, our shop, camping and a play area. Pilots from all over the world are welcome.", "Plan your visit")}
<div class="mosaic">
  <figure class="rv">{img("ramp", "Launch ramp on Sasso del Ferro above Lake Maggiore", 1400, 788)}<figcaption>Launch ramp, Sasso del Ferro</figcaption></figure>
  <figure class="rv d1">{img("field-aerial", "Aerial view of the Icaro landing field", 1400, 788)}<figcaption>30,000 m&sup2; landing field</figcaption></figure>
  <figure class="rv d2">{img("bar", "The Icaro Speed Bar clubhouse", 900, 506)}<figcaption>Icaro Speed Bar</figcaption></figure>
</div>
</div></section>
"""


def tiles(items):
    t = "".join(f'<a class="tile rv d{i % 4}" href="#"><span class="ic">{ICONS[ic]}</span><h3>{h}</h3><p>{p}</p></a>' for i, (ic, h, p) in enumerate(items))
    return f'<div class="tiles">{t}</div>'


def services_section(items, title="Everything after the sale.", eyebrow="Service"):
    return f"""<section class="pad tint"><div class="wrap">
{section_head(eyebrow, title, "Spare parts, manuals, dealers and repairs, all easy to find on any phone.")}
{tiles(items)}
</div></section>
"""


def contact_section(extra=""):
    return f"""<section class="pad dark on-dark" id="contact"><div class="wrap contact">
  <div class="ph rv">{img("team", "Gipsy and Saveria from the Icaro 2000 team", 900, 506)}</div>
  <div class="rv d1">
    <span class="eyebrow">Contact</span>
    <h2 style="margin-top:16px">Talk to Gipsy &amp; Saveria.</h2>
    <p class="lead" style="margin-top:18px">Questions about a glider, a helmet size or a visit to the field? Our team in Laveno is happy to help.</p>
    <dl>
      <dt>Phone</dt><dd><a href="tel:+390332648335">+39 0332 64 83 35</a></dd>
      <dt>Email</dt><dd><a href="mailto:staff@icaro2000.com">staff@icaro2000.com</a></dd>
      <dt>Visit</dt><dd>Vicolo Molino 6, 21014 Laveno Mombello (VA), Italy</dd>
    </dl>
    <div class="ctas" style="display:flex;gap:12px;margin-top:30px;flex-wrap:wrap"><a class="btn btn-white" href="#">Send a message {ARR}</a><a class="btn btn-ghost" href="#">Find a dealer</a></div>
    {extra}
  </div>
</div></section>
"""


def footer(cols, note):
    c = "".join(f'<div><h4>{h}</h4><ul>{"".join(LI.format(x) for x in items)}</ul></div>' for h, items in cols)
    return f"""<footer class="ftr"><div class="wrap">
  <div class="top">
    <div><a class="wm" href="#top"><b>ICARO</b><span>2000</span></a><p style="margin-top:14px;max-width:34ch">Hang gliders and certified sports helmets, designed and made in Italy since 1983.</p>
      <div class="social"><a href="{FB}" aria-label="Icaro 2000 on Facebook">{FB_SVG}</a><a href="{IG}" aria-label="Icaro 2000 on Instagram">{IG_SVG}</a></div></div>
    {c}
  </div>
  <div class="bot"><span>&copy; 2026 Icaro 2000 srl &middot; VAT IT01265610129 &middot; Icaro and Icaro 2000 are registered trade marks.</span><span>{note}</span></div>
</div></footer>
"""


def ribbon(label):
    return f'<div class="mock"><b>Mock-up</b><span>{label}</span><a href="index.html">All versions</a></div>\n'


def tail():
    return '<script src="app.js" defer></script>\n</body>\n</html>\n'


SERVICE_TILES = [
    ("shop", "E-shop", "Helmets, accessories and spare parts, shipped from Italy."),
    ("tool", "Revisions & repairs", "Book a check-up or repair with the team that built your glider."),
    ("book", "Manuals", "Every glider and helmet manual as a PDF, in your language."),
    ("school", "Schools & dealers", "Find an Icaro school or dealer near you on a map."),
]

# ---------------------------------------------------------------- Option A
def page_one_brand():
    nav = [("Hang gliders", "#gliders"), ("Helmets", "#helmets"), ("Landing field", "#field"), ("About", "#"), ("Contact", "#contact")]
    worlds = f"""<section class="pad"><div class="wrap">
{section_head("Two crafts, one name", "Protect your passion.", "Icaro 2000 builds the gliders world champions fly, and the helmets that keep pilots, skiers and riders safe. Pick your world.")}
<div class="split">
  <a class="world rv" href="#gliders">{img("laminar-lake", "Icaro Laminar hang glider over Lake Maggiore", 1400, 788)}<div class="txt"><span class="k">Since 1983</span><h3>Hang gliders</h3><p>Laminar, Alto, Piuma and Pi-Bi. Designed by champions, sewn by hand in Laveno.</p><span class="go">Explore gliders {ARR}</span></div></a>
  <a class="world rv d1" href="#helmets">{img("helmet-honorin", "Pilot wearing an Icaro carbon helmet", 1400, 788)}<div class="txt"><span class="k">Certified &middot; Made in Italy</span><h3>Helmets</h3><p>Air, snow, water and land. Certified helmets for every sport, shipped from our e-shop.</p><span class="go">Explore helmets {ARR}</span></div></a>
</div>
</div></section>
"""
    html = (
        head("Icaro 2000 | Hang gliders & helmets, made in Italy (mock-up A)", "Mock-up of a unified Icaro 2000 homepage")
        + header("", nav, "Shop helmets")
        + "<main>\n"
        + hero("hero-alto", "Pilot flying the orange Icaro Alto hang glider", "Laveno Mombello &middot; Lake Maggiore", "Made in Italy. <em>Flown by champions.</em>",
               "Hang gliders and certified sports helmets, designed and built at the foot of Sasso del Ferro since 1983.",
               [("Hang gliders", "#gliders", "btn-white"), ("Helmets", "#helmets", "btn-ghost")], "Alto &middot; Sport class 1<br>World champion")
        + stats([("10<sup>&times;</sup>", "World champions"), ("9<sup>&times;</sup>", "European champions"), ("1983", "Building in Laveno since"), ("100%", "Made in Italy")])
        + worlds
        + gliders_section(tint=True)
        + champions_band()
        + helmets_section(dark=False)
        + configurator_section()
        + craft_section()
        + field_section()
        + services_section(SERVICE_TILES)
        + contact_section()
        + "</main>\n"
        + footer([("Hang gliders", ["Laminar", "MastR", "Alto", "Piuma 2025", "RX bip", "Pi-Bi"]),
                  ("Helmets", ["Air sports", "Snow", "Skydiving", "Motor & ultralight", "Carbon", "E-shop & outlet"]),
                  ("Icaro 2000", ["About us", "Hall of fame", "News", "Landing field", "Dealers", "Contact"])],
                 "One site for the whole brand")
        + ribbon("Option A: one brand, one site")
        + tail()
    )
    (OUT / "one-brand.html").write_text(html)


# ---------------------------------------------------------------- Option B1
def page_hang_gliders():
    nav = [("Gliders", "#gliders"), ("Configurator", "#config"), ("Hall of fame", "#"), ("Landing field", "#field"), ("Dealers", "#"), ("Contact", "#contact")]
    sister = f"""<section class="pad" style="padding-top:0"><div class="wrap"><a class="sister rv" href="helmets.html"><div><h3>Icaro Helmets</h3><p>Certified helmets for air, snow, water and land, from the same workshop.</p></div><span class="btn btn-white">Visit the helmet site {ARR}</span></a></div></section>"""
    cfg = configurator_section().replace('<section class="pad">', '<section class="pad" id="config">', 1)
    html = (
        head("Icaro Hang Gliders | Laminar, Alto, Piuma, Pi-Bi (mock-up B)", "Mock-up of the Icaro hang glider homepage")
        + header("Hang gliders", nav, "Configure a sail")
        + "<main>\n"
        + hero("hero-laminar", "Icaro Laminar hang glider in flight against the sun", "Icaro hang gliders", "Leadership, <em>certified by results.</em>",
               "Ten world titles and nine European titles. The Laminar, the Alto and the gliders that followed are designed by champions and built by hand on Lake Maggiore.",
               [("Explore the gliders", "#gliders", "btn-white"), ("Configure your sail", "#config", "btn-ghost")], "Laminar<br>World champion glider")
        + stats([("10<sup>&times;</sup>", "World champions"), ("9<sup>&times;</sup>", "European champions"), ("6", "Gliders in the range"), ("1983", "Building in Laveno since")])
        + gliders_section()
        + champions_band("ploner")
        + cfg
        + craft_section()
        + field_section()
        + services_section(SERVICE_TILES[1:] + [("tag", "Accessories", "Speedbars, wingtips, bags and competition parts.")])
        + contact_section()
        + sister
        + "</main>\n"
        + footer([("Gliders", ["Laminar", "MastR", "Alto", "Piuma 2025", "RX bip", "Pi-Bi"]),
                  ("Pilots", ["Sail configurator", "Revisions & repairs", "Manuals", "Hang gliding schools", "Dealers"]),
                  ("Icaro 2000", ["About us", "Hall of fame", "News", "Video", "Landing field", "Icaro Helmets"])],
                 "icaro2000.com")
        + ribbon("Option B: hang glider site")
        + tail()
    )
    (OUT / "hang-gliders.html").write_text(html)


# ---------------------------------------------------------------- Option B2
def page_helmets():
    nav = [("Air", "#helmets"), ("Snow", "#helmets"), ("Skydiving", "#helmets"), ("Motor", "#helmets"), ("Safety", "#safety"), ("Dealers", "#"), ("Contact", "#contact")]
    safety = f"""<section class="pad" id="safety"><div class="wrap feature">
  <div class="media rv">{img("lab", "An Icaro helmet on a certification test rig", 1400, 788)}</div>
  <div class="rv d1">
    <span class="eyebrow">Safety &amp; certification</span>
    <h2>Tested before it ever meets your head.</h2>
    <p class="lead">Every Icaro helmet is certified to the European standard for its sport, and many carry dual certification so one helmet covers both air and snow.</p>
    <ul>
      <li>EN 966 for air sports, including the Sky Divo for skydiving</li>
      <li>Dual-certified models for flying and skiing</li>
      <li>Clear guides to sizing, fitting and when to replace your helmet</li>
    </ul>
    <div class="ctas"><a class="btn btn-blue" href="#">About EN certifications {ARR}</a></div>
  </div>
</div></section>
"""
    offers = f"""<section class="pad tint"><div class="wrap">
{section_head("Offers", "Good helmets, fair deals.", "Our e-shop, outlet and renewal offer in one place, instead of scattered banners.")}
<div class="cards c3">
  {card("renewal", "Helmet renewal offer", "Trade in your old helmet", "Send us your old helmet and get a discount on a new Icaro. Maximum protection, less waste.", None, "How it works")}
  {card("h-carbon", "Outlet", "Super helmets, super discounts", "Last-season colours and models, still certified and still made in Italy.", None, "Shop the outlet")}
  {card("gitana", "Photo &amp; video competition", "Show us your flight", "Share your best shots wearing an Icaro helmet and win a new one.", None, "Enter now")}
</div>
</div></section>
"""
    review = f"""<section class="band">
  {img("mateos-l", "Two pilots smiling in Icaro helmets", 1600, 900)}
  <div class="wrap">
    <span class="eyebrow" style="color:#fff">What pilots say</span>
    <blockquote style="margin-top:18px">Your customers' words, right here.</blockquote>
    <cite>Real reviews from your Feedback page would rotate in this space &middot; <a href="#" style="text-decoration:underline">Read all reviews</a></cite>
  </div>
</section>
"""
    sister = f"""<section class="pad" style="padding-top:0"><div class="wrap"><a class="sister rv" href="hang-gliders.html"><div><h3>Icaro Hang Gliders</h3><p>Ten world titles. See the gliders built in the same workshop.</p></div><span class="btn btn-white">Visit the glider site {ARR}</span></a></div></section>"""
    html = (
        head("Icaro Helmets | Certified sports helmets made in Italy (mock-up B)", "Mock-up of the Icaro Helmets homepage")
        + header("Helmets", nav, "E-shop")
        + "<main>\n"
        + hero("hero-helmet", "Hang glider pilot wearing an Icaro helmet in flight", "Air &middot; Snow &middot; Water &middot; Land", "Protect <em>your passion.</em>",
               "Certified helmets for every sport where your head matters, designed and built in Italy by the makers of world-champion hang gliders.",
               [("Shop helmets", "#helmets", "btn-white"), ("Find your helmet", "#helmets", "btn-ghost")], "Made in Laveno<br>Lake Maggiore, Italy")
        + stats([("6", "Sports covered"), ("EN", "Certified to European standards"), ("2-in-1", "Dual-certified models"), ("100%", "Made in Italy")])
        + helmets_section(dark=True)
        + safety
        + offers
        + review
        + services_section([("shop", "E-shop", "Every Icaro helmet, in stock and ready to ship."),
                            ("tool", "Headsets & parts", "Visors, pads, headsets and spare parts."),
                            ("book", "Manuals", "All helmet manuals as PDFs in five languages."),
                            ("pin", "Dealers", "Try a helmet on at a dealer near you.")], "Help with your helmet.", "Support")
        + contact_section()
        + sister
        + "</main>\n"
        + footer([("Helmets", ["Air sports", "Snow", "Skydiving", "Motor & ultralight", "Water", "Street luge & downhill"]),
                  ("Shop", ["E-shop", "Outlet", "Renewal offer", "Headsets", "Old models"]),
                  ("Help", ["Safety & EN certifications", "Manuals", "Dealers", "Feedback", "Icaro Hang Gliders"])],
                 "icaro-helmets.com")
        + ribbon("Option B: helmet site")
        + tail()
    )
    (OUT / "helmets.html").write_text(html)


# ---------------------------------------------------------------- chooser
def page_index():
    html = head("Icaro 2000 website mock-ups", "Homepage mock-ups for Icaro 2000, prepared by Paragliding Atlas") + f"""
<style>
.cover{{min-height:100svh;background:var(--ink);color:#fff;padding:clamp(28px,6vw,72px) 0}}
.cover h1{{font-size:clamp(40px,6.4vw,92px);margin:22px 0 18px;max-width:14ch}}
.opts{{display:grid;grid-template-columns:1fr 1fr;gap:20px;margin-top:48px}}
.opt{{background:var(--ink-2);border-radius:var(--radius);overflow:hidden;display:flex;flex-direction:column;transition:transform .3s}}
.opt:hover{{transform:translateY(-6px)}}
.opt .ph{{display:grid;gap:4px;aspect-ratio:16/9}}
.opt .ph.two{{grid-template-columns:1fr 1fr}}
.opt .ph img{{width:100%;height:100%;object-fit:cover}}
.opt .b{{padding:26px 26px 30px}}
.opt .k{{font:700 12px/1 var(--f-body);letter-spacing:.18em;color:#ffd36b;text-transform:uppercase}}
.opt h2{{font-size:clamp(26px,3vw,40px);margin:12px 0}}
.opt p{{color:rgba(255,255,255,.7);font-size:16px}}
.opt .links{{display:flex;gap:10px;flex-wrap:wrap;margin-top:20px}}
.note{{margin-top:44px;color:rgba(255,255,255,.55);font-size:14px;max-width:70ch}}
@media (max-width:820px){{.opts{{grid-template-columns:1fr}}}}
</style>
<main class="cover"><div class="wrap">
  <a class="wm" href="#"><b>ICARO</b><span>2000</span></a>
  <h1>A new home for Icaro online.</h1>
  <p class="lead" style="color:rgba(255,255,255,.75)">Two ways to bring icaro2000.com and icaro-helmets.com up to date, using your own photos and text. Same design, same quality: the difference is one site or two.</p>
  <div class="opts">
    <div class="opt">
      <a class="ph" href="one-brand.html">{img("hero-alto", "Option A preview", 2000, 1125)}</a>
      <div class="b"><span class="k">Option A</span><h2>One brand, one site</h2><p>Hang gliders and helmets together under Icaro 2000. One address, one shop, one place to keep up to date.</p>
        <div class="links"><a class="btn btn-white" href="one-brand.html">View homepage {ARR}</a></div></div>
    </div>
    <div class="opt">
      <div class="ph two"><a href="hang-gliders.html">{img("hero-laminar", "Option B hang glider site preview", 2000, 1125)}</a><a href="helmets.html">{img("hero-helmet", "Option B helmet site preview", 2000, 1125)}</a></div>
      <div class="b"><span class="k">Option B</span><h2>Two sites, one family</h2><p>Keep icaro2000.com for gliders and icaro-helmets.com for helmets, with a shared look and links between them.</p>
        <div class="links"><a class="btn btn-white" href="hang-gliders.html">Hang glider site {ARR}</a><a class="btn btn-ghost" href="helmets.html">Helmet site {ARR}</a></div></div>
    </div>
  </div>
  <p class="note">These are homepage mock-ups only: menus and buttons are for show. Photos and text come from the current Icaro websites. Prepared by Paragliding Atlas. Private preview, not listed on search engines.</p>
</div></main>
</body></html>
"""
    (OUT / "index.html").write_text(html)


if __name__ == "__main__":
    page_one_brand(); page_hang_gliders(); page_helmets(); page_index()
    print("built")
