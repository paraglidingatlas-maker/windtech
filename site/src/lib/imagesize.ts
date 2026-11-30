import fs from "node:fs";
const cache = new Map<string, { width: number; height: number } | null>();
export function imageSize(file: string): { width: number; height: number } | null {
  if (cache.has(file)) return cache.get(file)!;
  let out: { width: number; height: number } | null = null;
  try {
    const b = fs.readFileSync(file);
    if (b[0] === 0x89 && b[1] === 0x50) out = { width: b.readUInt32BE(16), height: b.readUInt32BE(20) };
    else if (b.toString("ascii", 0, 3) === "GIF") out = { width: b.readUInt16LE(6), height: b.readUInt16LE(8) };
    else if (b[0] === 0xff && b[1] === 0xd8) {
      let i = 2;
      while (i < b.length) {
        if (b[i] !== 0xff) { i++; continue; }
        const m = b[i + 1], len = b.readUInt16BE(i + 2);
        if (m >= 0xc0 && m <= 0xcf && m !== 0xc4 && m !== 0xc8 && m !== 0xcc) { out = { height: b.readUInt16BE(i + 5), width: b.readUInt16BE(i + 7) }; break; }
        i += 2 + len;
      }
    }
  } catch {}
  cache.set(file, out);
  return out;
}
