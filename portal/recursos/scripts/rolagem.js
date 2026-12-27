/* ---------- Progresso de leitura e voltar ao topo ---------- */
const bar = $(".progress__bar"), toTop = $(".to-top");
let ticking = false;
function onScroll() {
  const h = document.documentElement;
  const p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight);
  bar.style.transform = `scaleX(${Math.min(1, p)})`;
  toTop.classList.toggle("is-visible", h.scrollTop > 900);
  ticking = false;
}
window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(onScroll); } }, { passive: true });
onScroll();
/* O alvo #topo é o cabeçalho fixo (sticky): o navegador rolaria só até a posição atual dele,
   subindo aos poucos a cada clique. Por isso a rolagem vai direto ao início da página. */
toTop.addEventListener("click", (ev) => {
  ev.preventDefault();
  window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
  const t0 = Date.now();
  const fim = () => {
    if (window.scrollY > 2 && Date.now() - t0 < 1500) return requestAnimationFrame(fim);
    if (window.scrollY > 2) window.scrollTo(0, 0);
    $("#conteudo").focus({ preventScroll: true });
  };
  requestAnimationFrame(fim);
});

/* ---------- Entradas na rolagem (uma vez) ---------- */
$$('[data-anim="stagger"]').forEach((g) => [...g.children].forEach((c, i) => c.style.setProperty("--i", i)));
const targets = $$('[data-anim], .draw-line, .section');
if (animOn() && "IntersectionObserver" in window) {
  const io = new IntersectionObserver((entries) => entries.forEach((en) => {
    if (!en.isIntersecting) return;
    en.target.classList.add("is-in"); io.unobserve(en.target);
  }), { rootMargin: "0px 0px -10% 0px", threshold: 0.12 });
  targets.forEach((t) => io.observe(t));
} else {
  targets.forEach((t) => t.classList.add("is-in"));
}
