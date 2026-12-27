/* ---------- Vitrine de fotos da capa ----------
   Troca a cada 4 s (transição de 0,5 s). Para com o mouse em cima, com o foco do teclado dentro, com a aba
   escondida, pelo botão de pausar e para quem pede menos movimento no sistema. Cada segmento da linha é uma
   foto: o da foto atual se preenche enquanto ela está na tela; clicar num segmento troca a foto. */
$$(".vit").forEach((vit) => {
  const fotos = $$(".vit__foto", vit), etqs = $$(".vit__etq-i", vit), segs = $$(".vit__seg", vit), pausa = $(".vit__pausa", vit);
  const T = 4000; let i = 0, timer = null, pausado = reduceMotion, sobre = false;
  vit.style.setProperty("--vit-t", T / 1000 + "s");
  const mostrar = (k) => {
    i = (k + fotos.length) % fotos.length;
    fotos.forEach((f, n) => { f.classList.toggle("is-ativo", n === i); f.toggleAttribute("aria-hidden", n !== i); });
    etqs.forEach((x, n) => { x.hidden = n !== i; });
    segs.forEach((b, n) => { b.toggleAttribute("aria-current", n === i); if (n === i) b.setAttribute("aria-current", "true"); b.classList.toggle("is-feito", n < i); });
    // reinicia a animação do preenchimento
    const bar = segs[i] && segs[i].querySelector("i"); if (bar) { bar.style.animation = "none"; void bar.offsetWidth; bar.style.animation = ""; }
    agendar();
  };
  const parado = () => pausado || sobre || document.hidden;
  const agendar = () => {
    clearTimeout(timer);
    vit.classList.toggle("is-tocando", !reduceMotion && !pausado);
    vit.classList.toggle("is-parado", parado());
    if (!parado()) timer = setTimeout(() => mostrar(i + 1), T);
  };
  segs.forEach((b, n) => b.addEventListener("click", () => mostrar(n)));
  pausa.addEventListener("click", () => { pausado = !pausado; pausa.setAttribute("aria-pressed", pausado ? "true" : "false"); pausa.querySelector(".visually-hidden").textContent = pausado ? "Continuar as fotos" : "Pausar as fotos"; agendar(); });
  if (reduceMotion) pausa.setAttribute("aria-pressed", "true");
  vit.addEventListener("mouseenter", () => { sobre = true; agendar(); });
  vit.addEventListener("mouseleave", () => { sobre = false; mostrar(i); });
  vit.addEventListener("focusin", () => { sobre = true; agendar(); });
  vit.addEventListener("focusout", (ev) => { if (!vit.contains(ev.relatedTarget)) { sobre = false; agendar(); } });
  document.addEventListener("visibilitychange", agendar);
  agendar();
});
