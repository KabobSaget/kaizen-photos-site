// Checks that every internal link, image, video, script and stylesheet in public/ points to a real file.
// Run with `npm run check:links`. Exits with an error if anything is missing.
import { readdirSync, readFileSync, statSync, existsSync } from "node:fs";
import { join, dirname, posix } from "node:path";

const ROOT = "public";
const files = [];
const walk = (dir) => {
  for (const name of readdirSync(dir)) {
    const p = join(dir, name);
    if (statSync(p).isDirectory()) walk(p);
    else if (p.endsWith(".html")) files.push(p);
  }
};
walk(ROOT);

const redirects = new Set(
  readFileSync(join(ROOT, "_redirects"), "utf8")
    .split("\n")
    .filter((l) => l.trim() && !l.startsWith("#"))
    .map((l) => l.trim().split(/\s+/)[0]),
);

const exists = (url) => {
  const clean = url.split(/[?#]/)[0];
  if (clean === "" || redirects.has(clean.replace(/\/$/, ""))) return true;
  if (clean.startsWith("/api/")) return existsSync(join("functions", `${clean.replace(/\/$/, "")}.js`));
  const p = join(ROOT, clean);
  if (existsSync(p) && statSync(p).isFile()) return true;
  return existsSync(join(p, "index.html"));
};

let checked = 0;
const broken = [];
const attr = /\s(?:href|src|poster|action)="([^"]+)"/g;
for (const file of files) {
  const html = readFileSync(file, "utf8");
  const pagePath = "/" + posix.relative(ROOT, file.split("\\").join("/"));
  for (const [, raw] of html.matchAll(attr)) {
    if (/^(https?:|mailto:|tel:|data:|#)/.test(raw)) continue;
    const url = raw.startsWith("/") ? raw : posix.join(dirname(pagePath), raw);
    checked++;
    if (!exists(url)) broken.push(`${file}: ${raw}`);
  }
}

if (broken.length) {
  console.error(`Broken links (${broken.length}):\n` + broken.join("\n"));
  process.exit(1);
}
console.log(`All ${checked} internal links in ${files.length} pages point to real files.`);
