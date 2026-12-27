/* Servidor local para conferir a saída do build com os mesmos cabeçalhos e a mesma página 404 do IIS (lidos do web.config).
   Uso: node testes/servidor.mjs [pasta=site] [porta=8080]. Com API_CONTATO=http://localhost:5080, repassa /api para o serviço de contato. */
import http from "node:http";
import { readFileSync, existsSync, statSync } from "node:fs";
import path from "node:path";

const pasta = path.resolve(process.argv[2] || "site"), porta = +(process.argv[3] || 8080), api = process.env.API_CONTATO;
const TIPOS = { ".html": "text/html; charset=utf-8", ".css": "text/css", ".js": "text/javascript", ".json": "application/json", ".svg": "image/svg+xml",
  ".webp": "image/webp", ".jpg": "image/jpeg", ".png": "image/png", ".ico": "image/x-icon", ".woff2": "font/woff2", ".xml": "application/xml", ".txt": "text/plain" };
/* Lido a cada pedido: um novo build já vale sem reiniciar */
function cabecalhos() {
  const xml = existsSync(path.join(pasta, "web.config")) ? readFileSync(path.join(pasta, "web.config"), "utf8") : "";
  return Object.fromEntries([...xml.matchAll(/<add name="([^"]+)" value="([^"]+)" \/>/g)].map(([, k, v]) => [k, v.replace(/&#x27;/g, "'").replace(/&amp;/g, "&")]));
}

http.createServer((req, res) => {
  const u = new URL(req.url, "http://x");
  if (api && u.pathname.startsWith("/api")) {
    const alvo = http.request(api + req.url, { method: req.method, headers: req.headers }, (r) => { res.writeHead(r.statusCode, r.headers); r.pipe(res); });
    alvo.on("error", () => { res.writeHead(502); res.end(); });
    req.pipe(alvo); return;
  }
  let arq = path.join(pasta, path.normalize(decodeURIComponent(u.pathname)));
  if (!arq.startsWith(pasta)) { res.writeHead(400); res.end(); return; }
  if (existsSync(arq) && statSync(arq).isDirectory()) {
    if (!u.pathname.endsWith("/")) { res.writeHead(301, { Location: u.pathname + "/" + u.search }); res.end(); return; }
    arq = path.join(arq, "index.html");
  }
  const ok = existsSync(arq) && path.basename(arq) !== "web.config";
  if (!ok) arq = path.join(pasta, "404.html");
  if (!existsSync(arq)) { res.writeHead(404); res.end(); return; }
  res.writeHead(ok ? 200 : 404, { ...cabecalhos(), "Content-Type": TIPOS[path.extname(arq)] || "application/octet-stream" });
  res.end(readFileSync(arq));
}).listen(porta, () => console.log(`http://localhost:${porta} · ${pasta}`));
