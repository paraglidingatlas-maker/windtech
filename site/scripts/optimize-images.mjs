// Build responsive WebP versions of the photos the new design leads with,
// and cache YouTube thumbnails locally (no third-party request until a visitor presses play).
//
//   node scripts/optimize-images.mjs
//
// Reads  ../content/*.json  and  public/images/**  (mirror of the old site)
// Writes public/img/**.webp  and  src/data/image-manifest.json
import fs from "node:fs/promises";
import path from "node:path";
import sharp from "sharp";

const ROOT = process.cwd();
const CONTENT = path.resolve(ROOT, "../content");
const PUBLIC = path.join(ROOT, "public");
const OUT = path.join(PUBLIC, "img");
const MANIFEST = path.join(ROOT, "src/data/image-manifest.json");
const curation = JSON.parse(await fs.readFile(path.join(ROOT, "src/data/curation.json"), "utf8"));

const WIDTHS = [480, 960, 1600, 2400];
const jobs = new Map(); // src path -> max width wanted

const want = (p, max = 1600) => p && jobs.set(p, Math.max(jobs.get(p) ?? 0, max));

want(curation.homeHero, 2400);
for (const c of Object.values(curation.categories)) want(c, 1600);
want(curation.storyImage, 1600);

const products = [];
for (const f of await fs.readdir(path.join(CONTENT, "products"))) {
  const p = JSON.parse(await fs.readFile(path.join(CONTENT, "products", f), "utf8"));
  if (p.status !== "current") {
    // past models: only medium-size photos exist (~454px)
    for (const g of p.media.gallery ?? []) want(g.mr ?? g.lr, 480);
    continue;
  }
  products.push(p);
  for (const g of p.media.gallery ?? []) want(g.hr ?? g.mr, 1600);
  const cur = curation.products[p.slug] ?? {};
  want(cur.hero, 2400);
  want(cur.card, 960);
}
// news lead images (first image inside each recent post)
const newsIds = JSON.parse(await fs.readFile(path.join(CONTENT, "index.json"), "utf8")).news;
for (const id of newsIds) {
  const n = JSON.parse(await fs.readFile(path.join(CONTENT, "news", `${id}.json`), "utf8"));
  const m = n.i18n.en.body.match(/!\[[^\]]*\]\((\/images\/[^)\s]+)\)/);
  want(m?.[1] ?? n.icon, 960);
}

const manifest = {};
let made = 0;
for (const [src, max] of jobs) {
  const file = path.join(PUBLIC, src);
  try {
    await fs.access(file);
  } catch {
    console.warn("missing", src);
    continue;
  }
  const img = sharp(file).rotate();
  const meta = await img.metadata();
  const w0 = meta.autoOrient?.width ?? meta.width, h0 = meta.autoOrient?.height ?? meta.height;
  const base = src.replace(/^\/images\//, "").replace(/\.(jpe?g|png|gif)$/i, "");
  const widths = WIDTHS.filter((w) => w <= Math.min(max, w0));
  if (!widths.length || widths.at(-1) < Math.min(max, w0)) widths.push(Math.min(max, w0));
  const variants = [];
  for (const w of [...new Set(widths)]) {
    const out = path.join(OUT, `${base}-${w}.webp`);
    await fs.mkdir(path.dirname(out), { recursive: true });
    try {
      await fs.access(out);
    } catch {
      await sharp(file).rotate().resize({ width: w }).webp({ quality: 78 }).toFile(out);
      made++;
    }
    variants.push({ w, src: `/img/${base}-${w}.webp` });
  }
  manifest[src] = { width: w0, height: h0, variants };
}

// YouTube thumbnails
for (const p of products) {
  for (const id of p.media.youtube ?? []) {
    const key = `yt:${id}`;
    const out = path.join(OUT, "yt", `${id}.webp`);
    try {
      await fs.access(out);
    } catch {
      for (const q of ["maxresdefault", "sddefault", "hqdefault"]) {
        const r = await fetch(`https://i.ytimg.com/vi/${id}/${q}.jpg`);
        if (!r.ok) continue;
        await fs.mkdir(path.dirname(out), { recursive: true });
        // hqdefault/sddefault are 4:3 with letterbox bars: crop to 16:9
        const buf = Buffer.from(await r.arrayBuffer());
        const m = await sharp(buf).metadata();
        const h169 = Math.round((m.width * 9) / 16);
        await sharp(buf)
          .extract({ left: 0, top: Math.max(0, Math.round((m.height - h169) / 2)), width: m.width, height: Math.min(m.height, h169) })
          .resize({ width: 960, withoutEnlargement: true })
          .webp({ quality: 75 })
          .toFile(out);
        made++;
        break;
      }
    }
    manifest[key] = { src: `/img/yt/${id}.webp` };
  }
}

await fs.mkdir(path.dirname(MANIFEST), { recursive: true });
await fs.writeFile(MANIFEST, JSON.stringify(manifest, null, 2));
console.log(`images in manifest: ${Object.keys(manifest).length}, files written: ${made}`);
