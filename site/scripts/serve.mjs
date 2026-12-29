// Serves the finished site (out/) as a host would: index files, 404 page and the headers of vercel.json.
import { createReadStream, existsSync, readFileSync, statSync } from "node:fs";
import { createServer } from "node:http";
import path from "node:path";
import { createBrotliCompress } from "node:zlib";

const ROOT = path.join(import.meta.dirname, "../out");
const PORT = process.env.PORT ?? 4173;
const RULES = JSON.parse(readFileSync(path.join(import.meta.dirname, "../vercel.json"), "utf8")).headers;
const TYPES = {
  html: "text/html; charset=utf-8", js: "text/javascript", css: "text/css", json: "application/json", svg: "image/svg+xml",
  webp: "image/webp", png: "image/png", jpg: "image/jpeg", ico: "image/x-icon", woff2: "font/woff2", mp3: "audio/mpeg",
  mp4: "video/mp4", glb: "model/gltf-binary", xml: "application/xml", txt: "text/plain; charset=utf-8",
  webmanifest: "application/manifest+json",
};

createServer((request, response) => {
  const url = decodeURIComponent(new URL(request.url, "http://localhost").pathname);
  let file = path.join(ROOT, url);
  if (!file.startsWith(ROOT)) return response.writeHead(403).end();
  if (existsSync(file) && statSync(file).isDirectory()) file = path.join(file, "index.html");
  const found = existsSync(file);
  if (!found) file = path.join(ROOT, "404.html");

  for (const { source, headers } of RULES) {
    if (new RegExp(`^${source}$`).test(url)) for (const { key, value } of headers) response.setHeader(key, value);
  }
  const type = TYPES[path.extname(file).slice(1)] ?? "application/octet-stream";
  response.setHeader("Content-Type", type);
  const size = statSync(file).size;
  const range = /^bytes=(\d+)-(\d*)$/.exec(request.headers.range ?? "");
  if (range) {
    const start = Number(range[1]);
    const end = range[2] ? Number(range[2]) : size - 1;
    response.writeHead(206, { "Content-Range": `bytes ${start}-${end}/${size}`, "Content-Length": end - start + 1 });
    createReadStream(file, { start, end }).pipe(response);
  } else if (/text|json|xml/.test(type) && request.headers["accept-encoding"]?.includes("br")) {
    response.writeHead(found ? 200 : 404, { "Content-Encoding": "br" });
    createReadStream(file).pipe(createBrotliCompress({ params: { 1: 5 } })).pipe(response); // 1 is the quality setting
  } else {
    response.writeHead(found ? 200 : 404, { "Content-Length": size, "Accept-Ranges": "bytes" });
    createReadStream(file).pipe(response);
  }
}).listen(PORT, () => console.log(`http://localhost:${PORT}`));
