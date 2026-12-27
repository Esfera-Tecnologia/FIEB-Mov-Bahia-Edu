/* ---------- Fale conosco: validação e envio (RF40) ----------
   Envia para o serviço de contato (pasta api/), no endereço de portal.json → contato.endpoint. */
const fc = $("#form-contato");
if (fc) {
  const ok = $("#fc-ok"), erros = $("#fc-erros"), msg = $("#fc-msg"), cont = $("#fc-msg-cont"), mun = $("#fc-mun");
  const fmt = (n) => n.toLocaleString("pt-BR");
  const conta = () => { const r = 2000 - msg.value.length; cont.textContent = r === 2000 ? "Até 2.000 caracteres." : `${fmt(r)} ${r === 1 ? "caractere restante" : "caracteres restantes"}.`; };
  msg.addEventListener("input", () => { clearTimeout(msg._t); msg._t = setTimeout(conta, 400); });
  const regras = [
    ["fc-nome", (v) => v.trim().length >= 2 ? "" : "Informe o seu nome."],
    ["fc-email", (v) => !v.trim() ? "Informe o seu e-mail." : (/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(v.trim()) ? "" : "Informe um e-mail válido, como nome@exemplo.com.br.")],
    ["fc-msg", (v) => v.trim().length >= 10 ? "" : (v.trim() ? "Escreva uma mensagem com pelo menos 10 caracteres." : "Escreva a sua mensagem.")],
    ["fc-aceite", (_, el) => el.checked ? "" : "Para enviar, é preciso aceitar a Política de Privacidade."],
  ];
  const validar = (id) => {
    const [, f] = regras.find((r) => r[0] === id), el = $("#" + id), m = f(el.value, el);
    $(`#${id}-erro`).textContent = m; if (m) el.setAttribute("aria-invalid", "true"); else el.removeAttribute("aria-invalid");
    return m;
  };
  /* Revalida só campos que já mostram erro: ao digitar (corrige na hora) e ao sair do campo, com atraso
     para que a mudança de altura não desloque o botão no meio de um clique. */
  regras.forEach(([id]) => {
    const el = $("#" + id), marcado = () => el.hasAttribute("aria-invalid") || $(`#${id}-erro`).textContent;
    if (id === "fc-aceite") { el.addEventListener("change", () => { if (marcado()) validar(id); }); return; }
    el.addEventListener("input", () => { if (marcado() && !regras.find((r) => r[0] === id)[1](el.value, el)) validar(id); });
    el.addEventListener("blur", () => { if (marcado()) setTimeout(() => validar(id), 250); });
  });
  /* captcha:inicio */
  /* CAPTCHA: Turnstile, reCAPTCHA v2 e hCaptcha têm a mesma forma de uso. O script do serviço só é carregado
     quando alguém começa a usar o formulário. Sem provedor configurado, nada é carregado. */
  const captcha = (() => {
    const c = CFG.contato.captcha, onde = $("#fc-captcha"); let id = null, pedido = false;
    const api = () => c && window[c.objeto];
    if (c && onde) fc.addEventListener("focusin", () => {
      if (pedido) return; pedido = true;
      window.mbeCaptchaPronto = () => { id = api().render(onde, { sitekey: c.chaveSite }); };
      const s = document.createElement("script"); s.src = `${c.script}?onload=mbeCaptchaPronto&render=explicit`; s.async = true;
      s.onerror = () => { pedido = false; s.remove(); };
      document.head.append(s);
    });
    return { token: () => (id !== null ? api().getResponse(id) : "") || "", renovar: () => { if (id !== null) api().reset(id); } };
  })();
  /* captcha:fim */
  const NAO_FOI = "Não foi possível enviar a mensagem agora.", MANTIDO = "O que você escreveu foi mantido. Tente novamente em instantes";
  const falha = (titulo, itens, comEmail) => {
    erros.className = "form-contato__erros form-contato__erros--falha";
    erros.innerHTML = `<p>${esc(titulo)}</p><ul>${itens.map((t) => `<li>${esc(t)}${comEmail ? `${comEmail} <a href="mailto:${esc(CFG.contato.email)}">${esc(CFG.contato.email)}</a>.` : ""}</li>`).join("")}</ul>`;
    erros.hidden = false; erros.focus();
  };
  fc.addEventListener("submit", async (ev) => {
    ev.preventDefault();
    const lista = regras.map(([id]) => [id, validar(id)]).filter(([, m]) => m);
    if (lista.length) {
      erros.className = "form-contato__erros";
      erros.innerHTML = `<p>${lista.length === 1 ? "Corrija 1 campo" : `Corrija ${lista.length} campos`} para enviar:</p><ul>${lista.map(([id, m]) => `<li><a href="#${id}">${esc(m)}</a></li>`).join("")}</ul>`;
      erros.hidden = false; erros.focus();
      return;
    }
    if (!CFG.contato.endpoint) { falha("O envio pelo formulário ainda não está disponível.", ["Por enquanto, escreva"], " para"); return; }
    /* captcha:inicio */
    const token = captcha.token();
    if (CFG.contato.captcha && !token) { falha("Falta a verificação contra envios automáticos.", ["Conclua a verificação, logo acima do botão, e envie de novo."]); return; }
    /* captcha:fim */
    const bt = $('button[type="submit"]', fc), corpo = {
      nome: $("#fc-nome").value.trim(), email: $("#fc-email").value.trim(), municipio: mun.value.trim(), mensagem: msg.value.trim(),
      aceite: $("#fc-aceite").checked, site: $("#fc-site").value, captcha: token,
    };
    const ocupado = (on) => { bt.toggleAttribute("aria-busy", on); if (on) bt.setAttribute("aria-busy", "true"); bt.disabled = on; bt.textContent = on ? "Enviando…" : "Enviar mensagem"; };
    ocupado(true);
    const ctl = new AbortController(), limite = setTimeout(() => ctl.abort(), 30000);
    try {
      const r = await fetch(CFG.contato.endpoint, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(corpo), signal: ctl.signal });
      if (r.ok) { erros.hidden = true; fc.hidden = true; ok.hidden = false; ok.focus(); return; }
      const d = await r.json().catch(() => ({}));
      if (r.status === 429) falha("Muitas mensagens em pouco tempo.", ["Aguarde alguns minutos e tente novamente."]);
      else if (r.status === 400 && Array.isArray(d.erros) && d.erros.length) falha("A mensagem não foi enviada.", d.erros);
      else falha(NAO_FOI, [MANTIDO], " ou escreva para");
    } catch { falha(NAO_FOI, [MANTIDO], " ou escreva para"); }
    finally { clearTimeout(limite); ocupado(false); captcha.renovar(); }
  });
  $("#fc-nova").addEventListener("click", () => { fc.reset(); conta(); ok.hidden = true; fc.hidden = false; $("#fc-nome").focus(); });
}
