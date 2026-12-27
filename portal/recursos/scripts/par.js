/* ---------- PAR: mapa e lista ligados (RF19) ----------
   Passar o mouse, tocar ou focar um município no mapa destaca o nome na lista; passar o mouse, focar ou tocar
   um nome da lista pinta o município no mapa. */
const parMapa = $(".mapa-par--grande");
if (parMapa) {
  const nomeEl = $("#par-nome"), bts = $$("#par-lista [data-par]");
  const marcar = (cod, rolar) => {
    const p = cod ? $(`path[data-cod="${cod}"]`, parMapa) : null;
    $$("path.is-ativo", parMapa).forEach((x) => x.classList.remove("is-ativo"));
    bts.forEach((b) => { const on = !!cod && b.dataset.par === String(cod); b.classList.toggle("is-ativo", on); b.setAttribute("aria-pressed", on ? "true" : "false"); });
    if (p) { p.classList.add("is-ativo"); p.parentNode.appendChild(p); }
    nomeEl.textContent = p ? p.querySelector("title").textContent : "";
    if (p && rolar && parMapa.getBoundingClientRect().top < 0) parMapa.scrollIntoView({ block: "nearest", behavior: reduceMotion ? "auto" : "smooth" });
  };
  $$("path.par", parMapa).forEach((p) => {
    p.setAttribute("role", "img"); p.setAttribute("aria-label", p.querySelector("title").textContent);
    ["mouseenter", "focus"].forEach((t) => p.addEventListener(t, () => marcar(p.dataset.cod)));
    p.addEventListener("click", () => marcar(p.dataset.cod));
  });
  bts.forEach((b) => {
    ["mouseenter", "focus"].forEach((t) => b.addEventListener(t, () => marcar(b.dataset.par)));
    b.addEventListener("click", () => marcar(b.dataset.par, true));
  });
}
