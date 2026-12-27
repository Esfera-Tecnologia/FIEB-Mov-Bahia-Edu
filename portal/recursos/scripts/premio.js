/* ---------- Prêmio: busca nas listas de premiados ----------
   Mostra em que edição e categoria o município aparece e destaca o nome nas listas. */
const pq = $("#premio-q");
if (pq) {
  const res = $("#premio-res");
  const itens = $$(".cat__lista li").map((li) => {
    const sec = li.closest("section.pg-bloco"), cat = li.closest(".cat");
    return { li, id: sec ? sec.id : "", tipo: cat ? cat.className.replace(/^cat cat--/, "") : "", n: normz(li.textContent), nome: li.textContent.trim(), ano: sec ? sec.querySelector(".pg-h2").textContent.trim() : "", cat: cat ? cat.querySelector(".cat__t").textContent.trim() : "" };
  });
  const buscar = () => {
    const q = normz(pq.value);
    itens.forEach((x) => x.li.classList.remove("is-achado"));
    if (q.length < 2) { res.textContent = ""; return; }
    const ach = itens.filter((x) => x.n.includes(q));
    ach.forEach((x) => x.li.classList.add("is-achado"));
    if (!ach.length) { res.innerHTML = '<p class="premio-busca__nada">Nenhum município com esse nome nas listas do Prêmio.</p>'; return; }
    const por = new Map();
    ach.forEach((x) => { if (!por.has(x.nome)) por.set(x.nome, []); por.get(x.nome).push(x); });
    // primeiro os nomes que começam com o que foi digitado
    const nomes = [...por.keys()].sort((a, b) => (normz(b).startsWith(q) - normz(a).startsWith(q)) || a.localeCompare(b, "pt-BR"));
    const max = 5, resto = nomes.length - max;
    res.innerHTML = "<ul>" + nomes.slice(0, max).map((n) => `<li><b>${esc(n)}</b><span class="premio-busca__selos">${por.get(n).map((x) => `<a class="selo-cat selo-cat--${x.tipo}" href="#${x.id}">${esc(x.ano)} · ${esc(x.cat)}</a>`).join("")}</span></li>`).join("") + "</ul>"
      + (resto > 0 ? `<p class="premio-busca__nada">E mais ${resto} ${resto === 1 ? "município" : "municípios"}. Continue digitando para refinar.</p>` : "");
  };
  pq.addEventListener("input", buscar);
  pq.form.addEventListener("submit", (ev) => ev.preventDefault());
}
