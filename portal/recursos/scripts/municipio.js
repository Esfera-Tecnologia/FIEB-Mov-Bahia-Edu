if ($("#municipio")) {
/* ---------- Consulta de dados do município (RF51) ----------
   Dados: window.MBE_ICA, gerado pelo build em dados/municipios.js. */
const ICA = window.MBE_ICA || { m: [] };
const LIST = ICA.m.map((x) => ({ ...x, k: normz(x.n) })).sort((a, b) => a.n.localeCompare(b.n, "pt-BR"));
const BYC = {}; LIST.forEach((x) => { BYC[x.c] = x; });
const pp = (n) => `${n > 0 ? "+" : n < 0 ? "−" : ""}${Math.abs(n)} ${Math.abs(n) === 1 ? "ponto percentual" : "pontos percentuais"}`;
const NIVEL = (nv) => nv === 0 ? "Abaixo do nível 1" : `Nível ${nv}`;
function faixaTxt(f) {
  const m = /\(([^)]*)\)/.exec(f || ""); if (!m) return "";
  const t = m[1].replace(/^entre/i, "Entre").replace(/^até/i, "Até").replace(/^acima/i, "Acima");
  return `${t} dos estudantes alfabetizados`;
}
function grafico(x, cw = 640) {
  const W = Math.round(Math.max(300, Math.min(640, cw))), H = W < 480 ? 260 : 300, L = 40, R = 16, T = 30, B = 40;
  const anos = [2023, 2024, 2025, 2026, 2027, 2028, 2029, 2030];
  const px = (a) => L + 22 + (a - 2023) * (W - L - R - 34) / 7, py = (v) => T + (100 - v) * (H - T - B) / 100;
  const obs = [2023, 2024, 2025].map((a, k) => [a, x.r[k]]).filter(([, v]) => v != null);
  const met = x.m.map((v, k) => [2024 + k, v]).filter(([, v]) => v != null);
  const path = (pts) => pts.map(([a, v], k) => `${k ? "L" : "M"}${px(a).toFixed(1)} ${py(v).toFixed(1)}`).join(" ");
  let g = "";
  [0, 20, 40, 60, 80, 100].forEach((v) => { g += `<line class="gr" x1="${L}" x2="${W - R}" y1="${py(v)}" y2="${py(v)}"/><text class="eixo" x="${L - 8}" y="${py(v) + 4}" text-anchor="end">${v}%</text>`; });
  anos.forEach((a) => { g += `<text class="eixo" x="${px(a)}" y="${H - B + 22}" text-anchor="middle">${W < 480 ? "’" + String(a).slice(2) : a}</text>`; });
  const valObs = Object.fromEntries(obs), valMet = Object.fromEntries(met);
  if (met.length) {
    g += `<path class="meta" d="${path(met)}"/>`;
    met.forEach(([a, v]) => { const acima = valObs[a] != null && v > valObs[a]; g += `<circle class="meta-p" cx="${px(a)}" cy="${py(v)}" r="3.5"/><text class="rot rot--meta" x="${px(a)}" y="${py(v) + (acima ? -10 : 18)}" text-anchor="middle">${v}%</text>`; });
  }
  if (obs.length) {
    g += `<path class="obs" d="${path(obs)}"/>`;
    obs.forEach(([a, v]) => { const abaixo = valMet[a] != null && valMet[a] > v; g += `<circle class="obs-p" cx="${px(a)}" cy="${py(v)}" r="5.5"/><text class="rot rot--obs" x="${px(a)}" y="${py(v) + (abaixo ? 22 : -12)}" text-anchor="middle">${v}%</text>`; });
  }
  if (x.r[1] != null && x.r[2] != null) {
    const d = x.r[2] - x.r[1], mx = (px(2024) + px(2025)) / 2, my = Math.min(py(x.r[1]), py(x.r[2]));
    const y = W < 480 ? T - 10 : (my - 30 < T ? Math.max(py(x.r[1]), py(x.r[2])) + 34 : my - 30);
    g += `<text class="var hand-svg" x="${mx + 4}" y="${y}" text-anchor="middle">${esc(pp(d))}</text>`;
  }
  return `<svg class="grafico" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="graf-desc"><desc id="graf-desc">Resultado observado em ${esc(x.n)}: ${obs.map(([a, v]) => `${a}, ${v}%`).join("; ")}. Meta anual: ${met.map(([a, v]) => `${a}, ${v}%`).join("; ") || "sem metas anuais"}.</desc>${g}</svg>`;
}
const ACOES = window.MBE_ACOES || {};
const MES3 = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"];
const dataBr = (iso) => { const [a, m, d] = iso.split("-"); return `${+d} ${MES3[+m - 1]} ${a}`; };
function localizador(c) {
  const svg = $("#mapa-niveis"), p = svg && svg.querySelector(`path[data-cod="${c}"]`); if (!p) return "";
  const b = p.getBBox();
  return `<svg class="loc" viewBox="${svg.getAttribute("viewBox")}" aria-hidden="true"><path d="${svg.querySelector(".mapa-nivel__contorno").getAttribute("d")}"/><path class="m" d="${p.getAttribute("d")}"/><circle cx="${b.x + b.width / 2}" cy="${b.y + b.height / 2}" r="${Math.max(b.width, b.height) / 2 + 16}"/></svg>`;
}
/* "O que já fizemos juntos": listas dos Textos Etapa 1 (PAR 2026, encontros 2026, Prêmio 2025 e 2026) */
function juntos(c) {
  const it = [];
  const P = ACOES.premio || {};
  Object.entries(P).forEach(([ano, cats]) => Object.entries(cats).forEach(([cat, cods]) => {
    if (!cods.includes(c)) return;
    it.push(`<li class="ok"><span><strong>${cat === "Menção honrosa" ? `Menção honrosa no Prêmio ${ano}` : `Prêmio Município Alfabetizador ${ano} · ${cat}`}</strong><small>${ano === "2025" ? "1ª edição, 15 dez 2025" : "2ª edição, 27 nov 2026"}${cat === "Menção honrosa" ? " · maiores avanços no ICA entre 2024 e 2025, em pontos percentuais" : ""}</small></span></li>`);
  }));
  if ((ACOES.par || []).includes(c)) it.push(`<li class="ok"><span><strong>Professores no PAR em 2026</strong><small>Programa Alfabetização Responsável</small></span></li>`);
  const sede = (ACOES.encontros || []).find(([k]) => k === c);
  if (sede) it.push(`<li class="ok"><span><strong>Sediou um encontro territorial</strong><small>${dataBr(sede[2])}</small></span></li>`);
  return it;
}
function folhaHTML(x) {
  const topo = `<div class="folha__topo"><b>Folha do município</b></div>
    <div class="folha__id"><div><h2 id="folha-nome" class="folha__nome" tabindex="-1"><small>Alfabetização em</small> ${esc(x.n)}</h2>
    <p class="folha__sub">Percentual de estudantes alfabetizados e metas anuais</p></div>${localizador(x.c)}</div>`;
  const pe = `<div class="folha__pe">
    <p class="folha__painel">Quer comparar municípios e ver mais indicadores?</p>
    <button type="button" class="btn btn--laranja" data-painel${CFG.painelUrl ? "" : " hidden"}>Abrir o Painel</button>
    <p class="folha__fontes">Fonte: Indicador Criança Alfabetizada (ICA) — MEC; dados organizados pelo Movimento Bahia pela Educação · Ano de referência: ${ICA.ano} · Atualização anual. “O que já fizemos juntos”: Textos do Movimento (Etapa 1).</p></div>`;
  const lista = juntos(x.c);
  const ladoJuntos = `<section class="licao"><h3><span class="hand">2.</span> O que já fizemos juntos</h3>${lista.length ? `<ul class="check">${lista.join("")}</ul>` : `<p class="nota">Ainda não há ações do Movimento registradas para ${esc(x.n)} nos textos publicados.</p>`}
    <ul class="folha__links"><li><a href="${CFG.base}acoes/formacoes/par/">PAR</a></li><li><a href="${CFG.base}acoes/formacoes/encontros-territoriais/">Encontros territoriais</a></li><li><a href="${CFG.base}acoes/premio/">Prêmio Município Alfabetizador</a></li></ul></section>`;
  if (x.sem) {
    return topo + `<div class="folha__grid"><div><section class="licao"><h3><span class="hand">1.</span> Como estamos</h3><p class="nota nota--red">Não há resultado do ICA disponível para este município.</p></section></div><aside class="lado">${ladoJuntos}</aside></div>` + pe;
  }
  const mAno = x.m[1], r25 = x.r[2];
  let resumo = "";
  if (mAno != null && r25 != null) {
    const d = r25 - mAno;
    resumo = `<p class="card-mun__resumo"><b>2025</b><span>${d === 0 ? "atingiu a meta do ano" : `${Math.abs(d)} ${Math.abs(d) === 1 ? "ponto percentual" : "pontos percentuais"} ${d > 0 ? "acima" : "abaixo"} da meta do ano`} (${mAno}%)</span></p>`;
  }
  const como = `<section class="licao"><h3><span class="hand">1.</span> Como estamos</h3>
    <div class="card-mun__grafico">${grafico(x)}</div>
    <p class="card-mun__leg"><span class="lg-obs">Resultado observado</span>${x.m.some((v) => v != null) ? '<span class="lg-meta">Meta anual</span>' : "<span>Sem metas anuais para este município</span>"}</p>
    ${resumo}</section>`;
  const selo = `<div class="selo nv${x.nv}"><p class="selo__nivel">${NIVEL(x.nv)}</p><div><p class="selo__faixa">${esc(faixaTxt(x.f))}</p>
    <p class="selo__frase">${esc(x.n)} chegou a ${r25}% em 2025${x.p != null ? `, com ${x.p}% de participação na avaliação` : ""}.</p></div></div>`;
  return topo + `<div class="folha__grid"><div>${como}</div><aside class="lado">${selo}${ladoJuntos}</aside></div>` + pe;
}
function escolher(c, opts = {}) {
  const x = BYC[c]; if (!x) return;
  const sec = $("#folha");
  sec.hidden = false;
  $("#folha-conteudo").innerHTML = folhaHTML(x);
  const gEl = $(".card-mun__grafico"); if (gEl) gEl.innerHTML = grafico(x, gEl.clientWidth);
  $("#mun-campo").value = x.n; fecharLista();
  $$("#mapa-muns path.sel").forEach((p) => p.classList.remove("sel"));
  const p = $(`#mapa-muns path[data-cod="${c}"]`); if (p) { p.classList.add("sel"); p.parentNode.append(p); }
  if (!opts.semUrl) { try { history.replaceState(null, "", "?municipio=" + c + "#folha"); } catch {} }
  sec.scrollIntoView({ behavior: reduceMotion || opts.instant ? "auto" : "smooth", block: "start" });
  $("#folha-nome").focus({ preventScroll: true });
}
$("#municipio").addEventListener("submit", (ev) => {
  ev.preventDefault();
  const v = normz($("#mun-campo").value), aviso = $("#mun-ajuda");
  if (v.length < 2) { aviso.textContent = "Digite ao menos 2 letras do nome do município."; $("#mun-campo").focus(); return; }
  const exato = LIST.find((x) => x.k === v), pref = LIST.filter((x) => x.k.startsWith(v));
  if (exato) return escolher(exato.c);
  if (pref.length === 1) return escolher(pref[0].c);
  if (pref.length > 1) { campoM.dispatchEvent(new Event("input")); aviso.textContent = `${pref.length} municípios começam assim. Escolha um na lista.`; return; }
  aviso.textContent = `Não encontramos “${$("#mun-campo").value}” entre os municípios da Bahia.`;
});
/* combobox acessível (ARIA 1.2) */
const campoM = $("#mun-campo"), lista = $("#mun-lista");
let ops = [], ativo = -1;
function fecharLista() { lista.hidden = true; campoM.setAttribute("aria-expanded", "false"); campoM.removeAttribute("aria-activedescendant"); ativo = -1; }
function marcar(k) {
  ativo = k; $$("li", lista).forEach((li, j) => li.setAttribute("aria-selected", String(j === k)));
  if (k >= 0) { campoM.setAttribute("aria-activedescendant", `mun-op-${k}`); $(`#mun-op-${k}`).scrollIntoView({ block: "nearest" }); }
}
campoM.addEventListener("input", () => {
  const v = normz(campoM.value);
  if (v.length < 2) { fecharLista(); return; }
  const ini = LIST.filter((x) => x.k.startsWith(v)), meio = LIST.filter((x) => !x.k.startsWith(v) && x.k.includes(v));
  ops = [...ini, ...meio].slice(0, 8);
  lista.innerHTML = ops.length ? ops.map((x, k) => `<li id="mun-op-${k}" role="option" aria-selected="false" data-cod="${x.c}">${esc(x.n)}${x.sem ? ' <small>sem resultado</small>' : ""}</li>`).join("") : `<li class="combo__nada" role="option" aria-disabled="true">Nenhum município encontrado</li>`;
  lista.hidden = false; campoM.setAttribute("aria-expanded", "true"); ativo = -1;
});
campoM.addEventListener("keydown", (ev) => {
  if (lista.hidden && ev.key === "ArrowDown") { campoM.dispatchEvent(new Event("input")); return; }
  if (ev.key === "ArrowDown") { ev.preventDefault(); if (ops.length) marcar((ativo + 1) % ops.length); }
  else if (ev.key === "ArrowUp") { ev.preventDefault(); if (ops.length) marcar((ativo - 1 + ops.length) % ops.length); }
  else if (ev.key === "Enter") { if (!lista.hidden && ativo >= 0 && ops[ativo]) { ev.preventDefault(); escolher(ops[ativo].c); } }
  else if (ev.key === "Escape") { fecharLista(); }
});
lista.addEventListener("mousedown", (ev) => { const li = ev.target.closest("li[data-cod]"); if (li) { ev.preventDefault(); escolher(+li.dataset.cod); } });
campoM.addEventListener("blur", () => setTimeout(fecharLista, 120));
document.addEventListener("click", (ev) => { const b = ev.target.closest("[data-mun]"); if (b) escolher(+b.dataset.mun); });
/* mapa por nível: clique e nome ao passar o mouse */
const gm = $("#mapa-muns"), tip = $("#mapa-tip"), figM = $(".mapa-nivel");
if (gm) {
  /* Clique ou toque no município abre a folha direto. */
  gm.addEventListener("click", (ev) => { const c = ev.target.dataset && ev.target.dataset.cod; if (c) escolher(+c); });
  gm.addEventListener("mousemove", (ev) => {
    const c = ev.target.dataset && ev.target.dataset.cod; const x = c && BYC[c];
    if (!x) { tip.hidden = true; return; }
    const r = figM.getBoundingClientRect();
    tip.textContent = x.sem ? `${x.n} · sem resultado` : `${x.n} · ${x.r[2]}% em 2025`;
    tip.style.left = (ev.clientX - r.left) + "px"; tip.style.top = (ev.clientY - r.top) + "px"; tip.hidden = false;
  });
  gm.addEventListener("mouseleave", () => { tip.hidden = true; });
}
const q0 = new URLSearchParams(location.search).get("municipio");
if (q0 && BYC[q0]) requestAnimationFrame(() => escolher(+q0, { semUrl: true, instant: true }));
/* Chegando de outra página por "Abra a folha do seu município" (/#municipio): foco no campo */
if (location.hash === "#municipio" && !q0) setTimeout(() => campoM.focus({ preventScroll: true }), 60);

}
