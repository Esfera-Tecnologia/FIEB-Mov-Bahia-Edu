/* ---------- Carrossel de logos das instituições integrantes ----------
   Rolagem nativa (funciona com toque, trackpad e teclado). Avança sozinho
   a cada 3 s, pausa com mouse/foco, fora da tela ou aba oculta, e não
   avança sozinho com "reduzir movimento" (WCAG 2.2.2: botão Pausar). */
const lv = $("#logos-viewport");
if (lv) {
  const tgl = $('[data-logos="toggle"]'), lbl = $(".logos__label", tgl);
  let playing = !reduceMotion, hover = false, visible = false, timer = null;
  const step = () => { const it = $(".logos__item", lv); return it ? it.getBoundingClientRect().width + 8 : 200; };
  const atEnd = () => lv.scrollLeft + lv.clientWidth >= lv.scrollWidth - 4;
  const go = (dir, amount) => {
    const beh = reduceMotion ? "auto" : "smooth";
    if (dir > 0 && atEnd()) lv.scrollTo({ left: 0, behavior: beh });
    else if (dir < 0 && lv.scrollLeft <= 4) lv.scrollTo({ left: lv.scrollWidth, behavior: beh });
    else lv.scrollBy({ left: dir * amount, behavior: beh });
  };
  const sync = () => {
    clearInterval(timer); timer = null;
    if (playing && !hover && visible && !document.hidden && lv.scrollWidth > lv.clientWidth + 4) timer = setInterval(() => go(1, step()), 3000);
    tgl.setAttribute("aria-pressed", String(!playing));
    tgl.classList.toggle("is-paused", !playing);
    lbl.textContent = playing ? "Pausar" : "Reproduzir";
  };
  tgl.addEventListener("click", () => { playing = !playing; sync(); });
  $('[data-logos="prev"]').addEventListener("click", () => go(-1, lv.clientWidth * .8));
  $('[data-logos="next"]').addEventListener("click", () => go(1, lv.clientWidth * .8));
  const box = lv.closest(".logos");
  box.addEventListener("mouseenter", () => { hover = true; sync(); });
  box.addEventListener("mouseleave", () => { hover = false; sync(); });
  box.addEventListener("focusin", () => { hover = true; sync(); });
  box.addEventListener("focusout", (e) => { if (!box.contains(e.relatedTarget)) { hover = false; sync(); } });
  lv.addEventListener("pointerdown", () => { playing = false; sync(); });
  document.addEventListener("visibilitychange", sync);
  if ("IntersectionObserver" in window) new IntersectionObserver((es) => { visible = es[0].isIntersecting; sync(); }).observe(lv);
  else { visible = true; }
  sync();
}
