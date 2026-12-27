/* ---------- Encontros territoriais: tabela ordenável (RF20) ---------- */
const tab = $("#enc-tab");
if (tab) {
  const tb = $("tbody", tab), ths = $$("th[aria-sort]", tab), est = $("#enc-status");
  const NOMES = { data: "data", municipio: "município", participantes: "participantes" };
  $$("[data-ordenar]", tab).forEach((b) => b.addEventListener("click", () => {
    const th = b.closest("th"), chave = b.dataset.ordenar;
    const dir = th.getAttribute("aria-sort") === "ascending" ? "descending" : "ascending";
    ths.forEach((t) => t.setAttribute("aria-sort", "none")); th.setAttribute("aria-sort", dir);
    const val = (tr) => chave === "participantes" ? +tr.dataset.participantes : tr.dataset[chave];
    const rows = $$("tr", tb).sort((x, y) => { const a = val(x), c = val(y); const r = a < c ? -1 : a > c ? 1 : 0; return dir === "ascending" ? r : -r; });
    rows.forEach((r) => tb.append(r));
    est.textContent = `Tabela ordenada por ${NOMES[chave]}, ${dir === "ascending" ? (chave === "participantes" ? "do menor para o maior" : chave === "data" ? "da mais antiga para a mais recente" : "de A a Z") : (chave === "participantes" ? "do maior para o menor" : chave === "data" ? "da mais recente para a mais antiga" : "de Z a A")}.`;
  }));
}
