/* ---------- Busca por palavra-chave (RF05) — no navegador, sem servidor ---------- */
let IDX = null, carga = null;
/* O índice só é baixado quando alguém abre a busca */
function carregarIndice() {
  carga ||= fetch(CFG.indiceBusca).then((r) => { if (!r.ok) throw new Error(r.status); return r.json(); })
    .then((d) => { IDX = d.map((p) => ({ ...p, nt: normz(p.t), nx: normz(p.x) })); if (campo.value) buscar(campo.value); })
    .catch(() => { carga = null; stEl.textContent = "Não foi possível carregar a busca. Verifique sua conexão e tente novamente."; });
  return carga;
}
const btnBusca = $("#btn-busca"), painelBusca = $("#painel-busca"), campo = $("#campo-busca");
const resEl = $("#busca-resultados"), stEl = $("#busca-status");
function closeSearch() { painelBusca.hidden = true; btnBusca.setAttribute("aria-expanded", "false"); }
btnBusca.addEventListener("click", () => {
  const open = btnBusca.getAttribute("aria-expanded") === "true";
  closeAllMega();
  if (open) { closeSearch(); return; }
  painelBusca.hidden = false; btnBusca.setAttribute("aria-expanded", "true"); campo.focus(); carregarIndice();
});
painelBusca.addEventListener("keydown", (ev) => { if (ev.key === "Escape") { closeSearch(); btnBusca.focus(); } });
function trechoMarcado(p, termos) {
  let pos = -1;
  termos.forEach((t) => { const i = p.nx.indexOf(t); if (i >= 0 && (pos < 0 || i < pos)) pos = i; });
  const a = Math.max(0, pos - 70), b = Math.min(p.x.length, (pos < 0 ? 0 : pos) + 150);
  let s = (a > 0 ? "…" : "") + p.x.slice(a, b) + (b < p.x.length ? "…" : "");
  let html = "", ns = normz(s), last = 0;
  const marks = [];
  termos.forEach((t) => { let i = ns.indexOf(t); while (i >= 0) { marks.push([i, i + t.length]); i = ns.indexOf(t, i + t.length); } });
  marks.sort((x, y) => x[0] - y[0]).forEach(([i, j]) => { if (i < last) return; html += esc(s.slice(last, i)) + "<mark>" + esc(s.slice(i, j)) + "</mark>"; last = j; });
  return html + esc(s.slice(last));
}
function buscar(q) {
  const termos = normz(q).split(/\s+/).filter((t) => t.length >= 2);
  resEl.innerHTML = "";
  if (!termos.length) { stEl.textContent = q.trim() ? "Digite ao menos 2 caracteres." : ""; return; }
  if (!IDX) { stEl.textContent = "Carregando a busca…"; carregarIndice(); return; }
  const res = IDX.map((p) => {
    let score = 0;
    for (const t of termos) {
      const inT = p.nt.includes(t), nX = p.nx.split(t).length - 1;
      if (!inT && !nX) return null;
      score += (inT ? 100 : 0) + Math.min(nX, 10);
    }
    return { p, score };
  }).filter(Boolean).sort((a, b) => b.score - a.score);
  if (!res.length) {
    stEl.textContent = `Nada encontrado para “${q.trim()}”.`;
    resEl.innerHTML = `<li class="busca-res__vazio">Veja as seções principais: <a href="${CFG.base}sobre/quem-somos/">Sobre o Movimento</a> · <a href="${CFG.base}acoes/formacoes/">Nossas ações</a> · <a href="${CFG.base}participe/fale-conosco/">Fale conosco</a></li>`;
    return;
  }
  stEl.textContent = `${res.length} ${res.length === 1 ? "página encontrada" : "páginas encontradas"} para “${q.trim()}”.`;
  resEl.innerHTML = res.map(({ p }) => `<li><a href="${esc(p.u)}"><span class="busca-res__secao">${esc(p.s)}</span><b>${esc(p.t)}</b><span class="busca-res__trecho">${trechoMarcado(p, termos)}</span></a></li>`).join("");
}
let bt; campo.addEventListener("input", () => { clearTimeout(bt); bt = setTimeout(() => buscar(campo.value), 180); });
$("#form-busca").addEventListener("submit", (ev) => { ev.preventDefault(); buscar(campo.value); const f = $("a", resEl); if (f && campo.value.trim()) f.focus(); });
