/* Confere a saída do build no navegador: todas as páginas em 4 larguras, acessibilidade (axe, WCAG 2.1 AA) e os principais fluxos.
   Uso: node testes/servidor.mjs <pasta> 8080   e, em outro terminal,   URL=http://localhost:8080 NAVEGADOR=chromium npm test
   Com FORMULARIO=envio, envia uma mensagem de teste (só com o serviço de contato apontado para uma caixa de teste). */
import { createRequire } from "node:module";
import { readFileSync } from "node:fs";
import * as pw from "playwright";

const URL_BASE = (process.env.URL || "http://localhost:8080").replace(/\/$/, ""), NAVEGADOR = process.env.NAVEGADOR || "chromium";
const AXE = readFileSync(createRequire(import.meta.url).resolve("axe-core/axe.min.js"), "utf8");
const nav = JSON.parse(readFileSync(new URL("../conteudo/dados/navegacao.json", import.meta.url)));
const rotas = [];
(function percorrer(l) { l.forEach((i) => { if (i.url) rotas.push(i.url === "/" ? "/" : i.url + "/"); percorrer(i.filhos || []); }); })([...nav.principal, ...nav.rodape]);

const falhas = []; const falha = (...t) => falhas.push(t.join(" "));
const navegador = await pw[NAVEGADOR].launch();
async function abrir(rota, largura, { consentiu = true, js = true } = {}) {
  const ctx = await navegador.newContext({ viewport: { width: largura, height: 850 }, reducedMotion: "reduce", bypassCSP: false, javaScriptEnabled: js });
  if (consentiu) await ctx.addInitScript(() => localStorage.setItem("mbe-consent", '{"midia":false}'));
  const p = await ctx.newPage();
  p.on("pageerror", (e) => falha(rota, largura, "erro de script:", e.message));
  p.on("console", (m) => { if (m.type() === "error" && !p.esperado && !/404 \(Not Found\)/.test(m.text())) falha(rota, largura, "console:", m.text().slice(0, 200)); });
  const r = await p.goto(URL_BASE + rota, { waitUntil: "load" });
  p.situacao = r.status();
  return p;
}

const links = new Set();
async function pagina(rota, largura) {
  const p = await abrir(rota, largura);
  if (p.situacao !== 200) falha(rota, "resposta", p.situacao);
  const r = await p.evaluate(async () => {
    const im = [...document.images]; im.forEach((i) => { i.loading = "eager"; });
    await Promise.all(im.map((i) => i.decode().catch(() => {})));
    const ids = [...document.querySelectorAll("[id]")].map((e) => e.id);
    return { sobra: document.documentElement.scrollWidth - innerWidth, h1: document.querySelectorAll("h1").length, ids: ids.filter((x, i) => ids.indexOf(x) !== i),
      quebradas: im.filter((i) => !i.naturalWidth).map((i) => i.src), semAlt: im.filter((i) => !i.hasAttribute("alt")).length,
      ancoras: [...document.querySelectorAll('a[href^="#"]')].map((a) => a.getAttribute("href").slice(1)).filter((h) => h && !document.getElementById(h)),
      links: [...document.links].map((a) => a.href.split("#")[0]).filter((h) => h.startsWith(location.origin)) };
  });
  r.links.forEach((l) => links.add(l));
  if (r.sobra > 0) falha(rota, largura, "rolagem horizontal de", r.sobra, "px");
  if (r.h1 !== 1) falha(rota, "h1:", r.h1);
  for (const k of ["ids", "quebradas", "ancoras"]) if (r[k].length) falha(rota, largura, k, r[k].join(", "));
  if (r.semAlt) falha(rota, "imagens sem alt:", r.semAlt);
  if (largura === 1366 || largura === 390) {
    await p.evaluate(AXE);
    const v = await p.evaluate(() => axe.run(document, { runOnly: ["wcag2a", "wcag2aa", "wcag21a", "wcag21aa"], resultTypes: ["violations"] }).then((x) => x.violations.map((y) => `${y.id} (${y.impact}, ${y.nodes.length}): ${y.nodes[0].target} ${y.nodes[0].any[0]?.message || ""}`)));
    v.forEach((x) => falha(rota, largura, "acessibilidade:", x));
  }
  await p.context().close();
}

const fluxos = {
  async "página 404"() {
    const p = await abrir("/nao-existe/", 1366);
    if (p.situacao !== 404 || !(await p.textContent("h1")).includes("não encontrada")) throw "não mostrou a página 404";
    return p;
  },
  async "busca"() {
    const p = await abrir("/acoes/premio/", 1366);
    await p.click("#btn-busca"); await p.fill("#campo-busca", "alfabetizacao inclusiva");
    await p.click("#busca-resultados a >> nth=0"); await p.waitForURL("**/alfabetizacao-inclusiva/");
    return p;
  },
  async "folha do município, pelo campo e pelo endereço"() {
    const p = await abrir("/", 1366);
    await p.fill("#mun-campo", "quixabeira"); await p.press("#mun-campo", "Enter");
    await p.waitForSelector("#folha-nome:has-text('Quixabeira')");
    if (await p.locator("#folha .check li").count() < 1) throw "sem ações do município";
    await p.goto(URL_BASE + "/?municipio=2919900"); await p.waitForSelector("#folha-nome:has-text('Macururé')");
    return p;
  },
  async "Painel pede permissão antes de carregar o Power BI"() {
    const p = await abrir("/acoes/painel-da-educacao/", 1366); const pedidos = []; p.esperado = true;
    await p.route(/powerbi\.com/, (r) => { pedidos.push(r.request().url()); return r.fulfill({ contentType: "text/html", body: "<p>painel</p>" }); });
    await p.click("[data-painel] >> nth=0"); await p.waitForSelector("#painel-consent:visible");
    if (pedidos.length) throw "carregou sem permissão";
    await p.click("[data-painel-permitir]"); await p.waitForSelector("iframe.painel-modal__frame:visible");
    if (!pedidos.length) throw "não carregou depois da permissão";
    await p.keyboard.press("Escape"); if (await p.locator("#painel-modal[open]").count()) throw "Esc não fechou";
    return p;
  },
  async "álbum do Flickr abre na janela"() {
    const p = await abrir("/acoes/formacoes/encontros-territoriais/", 1366); let ok = false; p.esperado = true;
    await p.route(/flickr\.com/, (r) => { ok = true; return r.fulfill({ contentType: "text/html", body: "<p>fotos</p>" }); });
    await p.click("[data-album] >> nth=0"); await p.click("[data-painel-permitir]"); await p.waitForSelector("iframe.painel-modal__frame:visible");
    if (!ok) throw "não carregou"; return p;
  },
  async "aviso de cookies e preferências"() {
    const p = await abrir("/", 390, { consentiu: false });
    await p.click('[data-cookie="recusar"]'); if (await p.isVisible("#cookie")) throw "o aviso não fechou";
    await p.reload(); if (await p.isVisible("#cookie")) throw "o aviso voltou";
    await p.click('[data-cookie="abrir"]'); await p.check("#ck-midia"); await p.click('[data-cookie="salvar"]');
    if (!(await p.evaluate(() => JSON.parse(localStorage.getItem("mbe-consent")).midia))) throw "não salvou"; return p;
  },
  async "menu do celular"() {
    const p = await abrir("/", 390);
    await p.click("#btn-menu"); await p.click(".m-l1__btn >> nth=0"); await p.click("#menu-mobile a:has-text('Histórico')"); await p.waitForURL("**/sobre/historico/"); return p;
  },
  async "busca do Prêmio e tabela dos encontros"() {
    const p = await abrir("/acoes/premio/", 1366);
    await p.fill("#premio-q", "mortugaba"); if (await p.locator("#premio-res .selo-cat").count() !== 2) throw "etiquetas do Prêmio";
    await p.press("#premio-q", "Enter"); if (!p.url().endsWith("/acoes/premio/")) throw "Enter saiu da página";
    await p.goto(URL_BASE + "/acoes/formacoes/encontros-territoriais/"); await p.click('[data-ordenar="participantes"]');
    const n = await p.$$eval("#enc-tab tbody tr", (l) => l.map((x) => +x.dataset.participantes));
    if (n.some((x, i) => i && x < n[i - 1])) throw "a tabela não ordenou"; return p;
  },
  async "conteúdo visível sem JavaScript"() {
    const p = await abrir("/sobre/historico/", 1366, { js: false, consentiu: false });
    if (!(await p.locator("main h2 >> nth=0").isVisible())) throw "conteúdo escondido"; return p;
  },
  async "Fale conosco"() {
    const p = await abrir("/participe/fale-conosco/", 1366);
    if (!(await p.locator("#form-contato").count())) { if (!(await p.locator('main a[href^="mailto:bahiapelaeducacao"]').count())) throw "sem formulário e sem e-mail"; return p; }
    await p.click("#form-contato button[type=submit]"); if (await p.locator("#fc-erros li").count() !== 4) throw "a validação não apontou os 4 campos";
    const preencher = async () => { await p.fill("#fc-nome", "Teste do portal"); await p.fill("#fc-email", "teste@exemplo.com"); await p.fill("#fc-msg", "Mensagem de teste do portal."); await p.check("#fc-aceite"); };
    await preencher(); p.esperado = true;
    if (await p.evaluate(() => window.PORTAL && !window.PORTAL.contato.endpoint)) {
      await p.click("#form-contato button[type=submit]"); await p.waitForSelector("#fc-erros:has-text('ainda não está disponível')");
      if (await p.isVisible("#fc-ok")) throw "confirmou um envio que não aconteceu";
      return p;
    }
    const alvo = "**/api/contato"; await p.route(alvo, (r) => r.fulfill({ status: 503 }));
    await p.click("#form-contato button[type=submit]"); await p.waitForSelector("#fc-erros:has-text('Não foi possível')");
    if ((await p.inputValue("#fc-msg")) === "") throw "a falha apagou a mensagem";
    await p.unroute(alvo);
    if (process.env.FORMULARIO === "envio") { p.esperado = false; await p.click("#form-contato button[type=submit]"); await p.waitForSelector("#fc-ok:visible"); }
    return p;
  },
};

const fila = [...rotas.flatMap((r) => [1366, 820, 390, 320].map((l) => () => pagina(r, l))),
  ...Object.entries(fluxos).map(([nome, f]) => async () => { let p; try { p = await f(); } catch (e) { falha(`fluxo "${nome}":`, String(e.message || e).split("\n")[0]); } await p?.context().close(); })];
const total = fila.length;
await Promise.all([1, 2, 3, 4].map(async () => { while (fila.length) await fila.shift()(); }));
for (const l of links) { const r = await fetch(l); if (r.status !== 200) falha("link quebrado:", l, r.status); }
await navegador.close();
console.log(falhas.length ? falhas.join("\n") : "", `\n${NAVEGADOR}: ${total} verificações, ${links.size} links internos, ${falhas.length} falhas`);
process.exit(falhas.length ? 1 : 0);
