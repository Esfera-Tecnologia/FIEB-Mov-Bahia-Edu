/* ---------- Histórico: um ano por página do caderno (RF52) ---------- */
const hist = $("#caderno-anos");
if (hist) {
  const pags = $$(".hist__pag", hist), anos = pags.map((p) => p.dataset.ano).sort();
  const btAno = $$("[data-hist-ano]", hist), st = $("#hist-status");
  $(".hist__nav", hist).hidden = false;
  let atual = null;
  const mostrar = (ano, foco) => {
    if (!anos.includes(ano) || ano === atual) return;
    pags.forEach((p) => { const on = p.dataset.ano === ano; p.hidden = !on; p.classList.toggle("vira-in", on && atual !== null && !reduceMotion); });
    btAno.forEach((b) => { if (b.dataset.histAno === ano) b.setAttribute("aria-current", "true"); else b.removeAttribute("aria-current"); });
    if (atual !== null) st.textContent = `Página de ${ano}`;
    const inicial = atual === null;
    atual = ano;
    if (foco) $(`#ano-${ano}`).focus({ preventScroll: true });
    if (!inicial) { try { history.replaceState(null, "", "#ano-" + ano); } catch {} }
  };
  btAno.forEach((b) => b.addEventListener("click", () => mostrar(b.dataset.histAno, true)));
  $(".hist__anos", hist).addEventListener("keydown", (ev) => {
    if (!["ArrowLeft", "ArrowRight"].includes(ev.key)) return;
    ev.preventDefault();
    const k = anos.indexOf(atual) + (ev.key === "ArrowRight" ? 1 : -1);
    if (anos[k]) { mostrar(anos[k]); btAno.find((b) => b.dataset.histAno === anos[k]).focus(); }
  });
  const h0 = (location.hash.match(/^#ano-(\d{4})$/) || [])[1];
  mostrar(h0 && anos.includes(h0) ? h0 : anos[anos.length - 1]);
  hist.classList.add("is-pronto");
}
