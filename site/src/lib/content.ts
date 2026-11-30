// Loads the structured content extracted from the old site (../content) and
// shapes it for the templates. Everything here runs at build time only.
import fs from "node:fs";
import path from "node:path";
import { marked } from "marked";
import { imageSize } from "./imagesize";
import manifest from "../data/image-manifest.json";
import curation from "../data/curation.json";

export const LANGS = ["en", "es", "fr"] as const;
export type Lang = (typeof LANGS)[number];

const CONTENT = path.resolve(process.cwd(), "../content");
const read = (rel: string) => JSON.parse(fs.readFileSync(path.join(CONTENT, rel), "utf8"));

// ---------------------------------------------------------------- types
export interface SpecRow { label: string; unit: string; values: string[] }
export interface ProductText {
  sections: string[];
  tagline: string;
  class?: string;
  blurb?: string;
  description: string[];
  characteristics: string[];
  specs: { sizeLabel: string; sizes: string[]; rows: SpecRow[] } | null;
  construction: { label: string; value: string }[];
  extraTables?: { header: string[]; rows: string[][] }[];
  certification: string;
  coloursIntro?: string;
  colourNames?: string[];
  reviews?: { id: string; title: string; image: string; excerpt: string; body: string }[];
  package?: string | null;
  quality?: string;
}
export interface Product {
  slug: string;
  oldSlug: string;
  name: string;
  status: "current" | "past";
  category: "paragliders" | "paramotor" | "reserves" | "kites";
  discipline: string;
  order: number;
  i18n: Record<Lang, ProductText>;
  media: {
    slides: string[];
    planform?: string;
    colours?: string[];
    gallery?: { lr: string; mr: string | null; hr: string | null }[];
    youtube: string[];
    vimeo: string[];
    manual?: { cover: string | null; pdf: string | null; file: string | null; available: boolean };
    brochure?: { cover: string | null; pdf: string | null; file: string | null; available: boolean };
    card?: string;
  };
}
export interface NewsItem {
  id: string; year: number; n: number; date: string; dateApprox?: boolean; icon: string | null;
  i18n: Record<Lang, { title: string; excerpt: string; body: string }>;
}

// ---------------------------------------------------------------- loaders
const index = read("index.json") as { products: { slug: string; status: string }[]; news: string[] };
const shared = read("shared.json");
export const company = shared.company as {
  name: string; legalName: string; address: string; poBox: string; phone: string; email: string;
  founded: number; social: Record<string, string>;
};

const productCache = new Map<string, Product>();
export function getProduct(slug: string): Product {
  if (!productCache.has(slug)) productCache.set(slug, read(`products/${slug}.json`));
  return productCache.get(slug)!;
}
export const allProducts = () => index.products.map((p) => getProduct(p.slug));
export const currentProducts = () =>
  allProducts().filter((p) => p.status === "current").sort((a, b) => catRank(a) - catRank(b) || a.order - b.order);
const CATS = ["paragliders", "paramotor", "reserves"] as const;
export type Category = (typeof CATS)[number];
export const categories = CATS;
const catRank = (p: Product) => CATS.indexOf(p.category as Category);

export function latestNews(n = 3): NewsItem[] {
  return index.news.slice(0, n).map((id) => read(`news/${id}.json`));
}
export const allNews = (): NewsItem[] => index.news.map((id) => read(`news/${id}.json`));
export const pastProducts = () =>
  allProducts().filter((p) => p.status === "past" && p.category !== "kites").sort((a, b) => a.name.localeCompare(b.name));

export interface Page { key: string; i18n: Record<Lang, { title: string; body: string }>; media: { slides?: string[] } }
export const getPage = (key: string): Page => read(`pages/${key}.json`);
export const totalModels = () => index.products.length;
export const yearsFlying = () => new Date().getFullYear() - company.founded;

// ---------------------------------------------------------------- text helpers
export const cap = (s = "") => s.charAt(0).toUpperCase() + s.slice(1);
export const classLine = (s = "") =>
  s.split("·").map((x) => cap(x.trim())).filter(Boolean).join(" · ");

export function productText(p: Product, lang: Lang): ProductText {
  const t = p.i18n[lang] ?? p.i18n.en;
  const en = p.i18n.en;
  const firstSentence = (t.description?.[0] ?? "").match(/^.{20,180}?[.!?…](?=\s|$)/)?.[0];
  return { ...en, ...t, class: t.class || t.tagline || en.class, blurb: t.blurb || firstSentence || en.blurb };
}

/** Short certification badge, e.g. "EN B", "DGAC", "EN 926-1". */
export function certBadge(p: Product, lang: Lang = "en"): string {
  const W = { en: ["EN certified", "Load tested"], es: ["Homologado EN", "Test de carga"], fr: ["Homologué EN", "Test de charge"] }[lang];
  const text = p.i18n.en.certification ?? "";
  const m = text.match(/\bEN[\s-]*([A-D])\b/);
  if (m) return `EN ${m[1]}`;
  const row = p.i18n.en.specs?.rows.find((r) => /certif/i.test(r.label));
  if (!row) return "";
  const vals = [...new Set(row.values.map((v) => v.replace(/^[A-D]\//, "").trim()).filter((v) => v && !/pend/i.test(v) && /^(?:EN|LTF|DHV|AFNOR|DGAC|ACPUL|[A-D]$|[12](?:-[23])?$|9\d\d-\d|load)/i.test(v)))];
  return vals
    .map((v) => /^9\d\d-\d$/.test(v) ? `EN ${v}`
      : /^[A-D]$/.test(v) ? `EN ${v}`
      : /^[12](?:-[23])?$/.test(v) ? `DHV ${v}`
      : /^EN\s*(\d{4,5})$/i.test(v) ? v.replace(/^EN\s*/i, "EN ")
      : /^EN$/i.test(v) ? W[0]
      : /load test/i.test(v) ? W[1] : v)
    .join(" / ");
}

export function sizesOf(p: Product, lang: Lang): string[] {
  return (productText(p, lang).specs?.sizes ?? []).filter(Boolean);
}

// ---------------------------------------------------------------- markdown
export function md(src = "", lang: Lang = "en"): string {
  const years = yearsFlying();
  const ordinal = lang === "en" ? `${years}${ordinalSuffix(years)}` : lang === "fr" ? `${years}e` : `${years}º`;
  let s = src
    .replace(/\{\{years_since_1995\}\}(?=\s*(?:years|años|ans)\b)/g, String(years))
    .replace(/\{\{years_since_1995\}\}/g, ordinal)
    .replace(/^-\s*\n\n/gm, "- ")          // old "- \n\n text" bullets
    .replace(/^•\s*/gm, "- ")
    .replace(/^(#{1,4} .*?)\s*(?:>|&gt;)\s*$/gm, "$1");
  // YouTube: a link out (no third-party embed or request until the visitor chooses to watch)
  s = s.replace(/\{\{youtube:([\w-]+)\}\}/g, (_, id) =>
    `<a class="md-video" href="https://www.youtube.com/watch?v=${id}" target="_blank" rel="noopener"><span>▶</span>YouTube</a>`);
  s = s.replace(/\{\{vimeo:(\d+)\}\}/g, (_, id) =>
    `<a class="md-video" href="https://vimeo.com/${id}" target="_blank" rel="noopener"><span>▶</span>Vimeo</a>`);
  let html = marked.parse(s, { async: false }) as string;
  // serve optimised images where we have them; lazy-load everything
  html = html.replace(/<img src="([^"]+)"/g, (_, src) => {
    const r = responsive(src);
    return r?.srcset
      ? `<img loading="lazy" decoding="async" src="${r.src}" srcset="${r.srcset}" sizes="(min-width: 800px) 720px, 92vw" width="${r.width}" height="${r.height}"`
      : (() => { const d = dims(src); return `<img loading="lazy" decoding="async" src="${src}"${d.width ? ` width="${d.width}" height="${d.height}"` : ""}`; })();
  });
  return html;
}
const ordinalSuffix = (n: number) => (n % 100 >= 11 && n % 100 <= 13 ? "th" : ({ 1: "st", 2: "nd", 3: "rd" } as Record<number, string>)[n % 10] ?? "th");

export function sharedPart(key: string, lang: Lang): string {
  return shared[lang]?.[key] ?? shared.en[key] ?? "";
}

/** "package contents" → { title, groups: [{label, items[]}] } */
export function packageList(key: string, lang: Lang) {
  const src = sharedPart(key, lang);
  const groups: { label: string; items: string[] }[] = [];
  let label = "";
  for (const block of src.split(/\n\n+/)) {
    const lines = block.split("\n").map((l) => l.trim()).filter(Boolean);
    if (lines[0]?.startsWith("###")) continue;
    if (lines.every((l) => l.startsWith("•"))) {
      groups.push({ label, items: lines.map((l) => l.replace(/^•\s*/, "")) });
      label = "";
    } else label = lines.join(" ");
  }
  return groups;
}

/** Custom colour / logo / Flyman options → cards. */
export function optionCards(lang: Lang) {
  const src = sharedPart("options", lang);
  const out: { image: string; title: string; text: string }[] = [];
  let note = "";
  const blocks = src.split(/\n\n+/);
  for (let i = 0; i < blocks.length; i++) {
    const im = blocks[i].match(/^!\[[^\]]*\]\(([^)]+)\)$/);
    if (im && blocks[i + 1]) {
      const m = blocks[i + 1].match(/^\*\*(.+?)\*\*\s*([\s\S]*)$/);
      if (m) { out.push({ image: im[1], title: m[1], text: m[2].trim() }); i++; continue; }
    }
    if (!im) note += (note ? " " : "") + blocks[i];
  }
  return { cards: out, note: note.replace(/\*\*/g, "") };
}

// ---------------------------------------------------------------- images
type Manifest = Record<string, { width?: number; height?: number; variants?: { w: number; src: string }[]; src?: string }>;
const M = manifest as Manifest;

export function responsive(src?: string | null) {
  if (!src) return null;
  const m = M[src];
  if (!m?.variants?.length) return { src, srcset: undefined, width: undefined, height: undefined };
  const v = m.variants;
  return {
    src: v[Math.min(1, v.length - 1)].src,
    srcset: v.map((x) => `${x.src} ${x.w}w`).join(", "),
    width: m.width,
    height: m.height,
    largest: v[v.length - 1].src,
  };
}
export const ytThumb = (id: string) => M[`yt:${id}`]?.src ?? `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;

export const curated = curation as {
  homeHero: string; storyImage: string;
  categories: Record<Category, string>;
  products: Record<string, { hero: string; card: string }>;
};
export const heroOf = (p: Product) =>
  curated.products[p.slug]?.hero ??
  (p.status === "current" ? p.media.gallery?.[0]?.hr : p.media.gallery?.find((g) => g.mr?.endsWith(".jpg"))?.mr) ??
  p.media.slides[0];
/** Paraglider photos in portrait usually have the wing near the top: keep it in frame when cropped wide. */
export const focusOf = (src?: string | null) => {
  const m = src ? M[src] : undefined;
  return m?.width && m?.height && m.height > m.width ? "50% 18%" : "50% 50%";
};
export const cardOf = (p: Product) => curated.products[p.slug]?.card ?? heroOf(p);

/** First real image inside a news post, falling back to its list icon. */
export function newsImage(n: NewsItem) {
  const m = n.i18n.en.body.match(/!\[[^\]]*\]\((\/images\/[^)\s]+)\)/);
  return m?.[1] ?? n.icon;
}

// ---------------------------------------------------------------- urls
export const url = {
  home: (l: Lang) => `/${l}/`,
  range: (l: Lang, cat?: string) => `/${l}/products/${cat ? `#${cat}` : ""}`,
  product: (l: Lang, slug: string) => `/${l}/products/${slug}/`,
  news: (l: Lang) => `/${l}/news/`,
  about: (l: Lang) => `/${l}/about/`,
  dealers: (l: Lang) => `/${l}/dealers/`,
  contact: (l: Lang) => `/${l}/contact/`,
};
export const swapLang = (pathname: string, to: Lang) => pathname.replace(/^\/(en|es|fr)\//, `/${to}/`);

/** width/height for an image under public/, so the browser reserves its space before it loads */
export function dims(src?: string | null): { width?: number; height?: number } {
  if (!src) return {};
  return imageSize(path.join(process.cwd(), "public", src)) ?? {};
}
