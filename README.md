# Windtech website rebuild — phases 1 & 2

Prototype of a modern, mobile-first rebuild of https://www.windtech.es, built from the
content already on the current site.

## View the prototype

The `prototype/` folder is the finished site, ready to open. It has to be served by a small local web server (double-clicking the HTML files won't work, because the pages link to each other by absolute paths). With [Node.js](https://nodejs.org) installed:

```bash
npx serve prototype
```

Then open the address it prints and go to `/en/`, `/es/` or `/fr/`. Screenshots are in `preview/`.

```
windtech-redesign/
├─ prototype/          The full built site (972 pages, 155 MB), ready to deploy or serve
├─ scripts/            Phase 1 tools (Python)
│  ├─ crawl.py           mirrors every page of the old site (EN/ES/FR)
│  ├─ extract.py         turns the old HTML into structured JSON
│  └─ download_images.py fetches every image the content uses
├─ content/            Phase 1 output — all site content as clean JSON (3.5 MB)
│  ├─ products/*.json    59 models (15 current, 44 past), all 3 languages
│  ├─ news/*.json        254 posts, 2002–2025, all 3 languages
│  ├─ pages/*.json       about, team, successes, press, contact, dealers, links
│  ├─ shared.json        quality control, warranty, package contents, options, company info
│  ├─ redirects.json     1,405 old URL → new URL mappings (for launch / SEO)
│  └─ images.txt         every image path referenced
├─ site/               Phase 2 — the new site (Astro 7, static output)
│  ├─ src/data/curation.json   which photo leads each product (easy to swap)
│  ├─ scripts/optimize-images.mjs  builds responsive WebP versions
│  └─ public/images/   mirror of the old site's images (not in git, re-downloadable)
└─ preview/            screenshots of the prototype
```

## Phase 1 — content extraction (done)

| What | Count |
|---|---|
| Pages crawled | 1,244 (415 EN · 414 ES · 415 FR), 0 failures |
| Products | 59 (15 current, 44 past), each with specs, construction, certification, colours, gallery, videos, reviews, manual |
| News posts | 254 (2002–2025) × 3 languages, with dates, titles, excerpts and full text |
| Product reviews | 37 full magazine reviews |
| Images | ~2,680 downloaded (173 MB originals) → 465 optimised WebP files (43 MB) for the new design |
| Redirects | 1,405 old URLs mapped to the new structure so Google rankings carry over |

### Problems on the live site found during extraction
- **The server isn't running PHP**, so its PHP code is sent to visitors as plain text instead of being executed. As a result, on every page the footer, the social links, the *quality control*, *warranty* and *package contents* sections, and the top language switcher are all missing or broken. (The text existed in separate files; it has been recovered.)
- **No analytics since July 2023**: the site still uses Google Universal Analytics (UA-3066761-1), which Google shut down.
- Fixed 720px layout (`<meta name="viewport" content="width = 720">`), so phones show a shrunken desktop page.
- No logo file exists anywhere on the site: the "Windtech" wordmark only appears baked into the banner photos.

### Content Windtech should check or fix (carried over as-is)
- Typos in the English data: "projected **spam**" (Mad Max-2 specs), "**pannels**" and "**certificaton**" (WindSOS Drive specs), "**enhaced** stability" (WindSOS Cube), "entry the Speedflying **word**" (Hydro), "these **opciones**" (customisation note), "**paralite** wing" (Dune news post).
- **7 of 15 current wings have no manual PDF** ("coming soon"): Altair, Honey-3, Bios, Loop-2, Hydro, Dune, Ru-Bi-3.
- The Press page still says "under construction".
- Kinetik-3 has no card text in French (the new site falls back to the first sentence of its French description).
- Reserve certifications are listed inconsistently (AFNOR / EN / EN12491). Windtech should confirm what each badge should say.

## Phase 2 — design direction (done)

**Built:** homepage, product range page and the product page template. The template is data-driven, so **all 15 current models** have a page in **English, Spanish and French** (72 pages in total). News, About, Dealers and Contact are placeholders until phase 3.

**Design:**
- **Type:** a single variable font (Archivo, self-hosted). It's set expanded and heavy for headlines and normal width for text.
- **Colour:** Cantabrian sea blue plus a signal red (the colour of most Windtech wings) on warm off-white paper.
- **Photography:** the existing high-res gallery shots from the Asturian coast.

**Product page:**
- Full-bleed hero, then a sticky section bar (Overview, Technical data, Colours, Gallery, Videos, Reviews, Manual & warranty).
- Key-features list and planform drawing.
- Spec table with size highlighting.
- Construction, certification and package-contents cards.
- Colour swatches and customisation options.
- Photo gallery with lightbox (keyboard and swipe).
- Click-to-play YouTube: nothing loads from YouTube until a visitor presses play, which helps with GDPR.
- Magazine review with an expandable full text, quality and warranty sections, and related wings.

**Tested:**
- All 51 homepage, range and product URLs return 200 with no console errors.
- No horizontal scroll at 360 px or 1280 px.
- The language switcher keeps you on the equivalent page.
- The lightbox, video, filters, size highlighting and mobile menu were each tested in a real browser.

**Built for launch:** hreflang tags for the three languages, canonical URLs, Open Graph images, and schema.org Organization/Product data. Pages are currently set to `noindex` because this is a prototype; remove that before launch.

### Run it locally
```bash
cd site
npm install
npm run build
npm run preview        # http://localhost:4321/en/
```
To rebuild everything from scratch (fresh clone): run `scripts/crawl.py`, then `scripts/extract.py`, then `scripts/download_images.py`, then `npm run images` in `site/`. Each script's usage line is at the top of the file.

## Needed from Windtech before phase 3
1. Confirmation they've approved the rebuild and the use of their content.
2. **The vector logo**. The wordmark in the prototype is a placeholder.
3. Who will update the site, which decides whether it needs a CMS.
4. What to keep: the 44 past models (archive?), all 24 years of news, the 22 links pages.
5. Hosting and domain access, the email address that should receive form enquiries, a dealer list (if they want a map), and a GA4 or other analytics account.
6. The typo and content fixes above.
