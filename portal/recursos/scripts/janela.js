/* ---------- Janela de conteúdo incorporado (RF47 Painel · RF20 álbuns do Flickr) ----------
   Uma única janela modal. Cada gatilho informa o que carregar: [data-painel] abre o Power BI;
   [data-album="id"] abre o álbum do Flickr (embed oficial do Flickr). Ambos são "conteúdo incorporado
   de terceiros" (RF43): sem consentimento, a janela pede permissão antes de carregar. */
const dlg = $("#painel-modal"), corpo = $("#painel-corpo");
let abridor = null, ifr = null, tmo = null, atual = null;
if (!CFG.painelUrl) $$("[data-painel]").forEach((b) => { b.hidden = true; });
/* O Painel abre sempre dentro da janela: sem link (link: ""), os atalhos para nova aba ficam ocultos. */
const PAINEL = { chave: "painel", titulo: "Painel da Educação dos Municípios", nome: "o painel", servico: "Power BI (Microsoft)",
  src: CFG.painelUrl, url: CFG.painelUrl, link: "", frame: "Painel da Educação dos Municípios (Power BI)" };
/* data-album-tipo="foto": o endereço é de uma foto do Flickr, não de um álbum */
const ALBUM = (a) => {
  const foto = a.dataset.albumTipo === "foto", titulo = a.dataset.albumTitulo || "Fotos do encontro";
  return { chave: "album-" + a.dataset.album, titulo, nome: foto ? "a foto" : "o álbum de fotos", servico: "Flickr",
    src: `https://embedr.flickr.com/${foto ? "photos" : "photosets"}/${a.dataset.album}`, url: a.href,
    link: foto ? "Ver no Flickr" : "Ver o álbum completo no Flickr", frame: titulo + " (Flickr)" };
};
function preparar(m) {
  atual = m;
  $("#painel-titulo").textContent = m.titulo;
  $$("[data-m=nome]", dlg).forEach((x) => { x.textContent = m.nome; });
  $$("[data-m=Nome]", dlg).forEach((x) => { x.textContent = m.nome.charAt(0).toUpperCase() + m.nome.slice(1); });
  $$("[data-m=servico]", dlg).forEach((x) => { x.textContent = m.servico; });
  $$("[data-m=link]", dlg).forEach((x) => { x.textContent = m.link; });
  $$("[data-painel-link]", dlg).forEach((a) => { a.href = m.url || "#"; a.hidden = !m.link; });
  dlg.classList.toggle("painel-modal--album", m.chave !== "painel");
  // o aviso do cadastro só aparece ao abrir o Painel (não vale para os álbuns)
  const aviso = $("#painel-aviso"); if (aviso) aviso.hidden = m.chave !== "painel";
}
function estado(id) { ["painel-carregando", "painel-consent", "painel-erro"].forEach((k) => { $("#" + k).hidden = k !== id; }); if (ifr) ifr.hidden = id !== null; }
function carregar() {
  if (ifr) ifr.remove();
  estado("painel-carregando");
  ifr = document.createElement("iframe");
  ifr.title = atual.frame; ifr.dataset.chave = atual.chave;
  ifr.src = atual.src; ifr.setAttribute("allowfullscreen", ""); ifr.loading = "eager";
  ifr.className = "painel-modal__frame"; ifr.hidden = true;
  let ok = false;
  ifr.addEventListener("load", () => { ok = true; clearTimeout(tmo); $("#painel-carregando").hidden = true; ifr.hidden = false; });
  clearTimeout(tmo); tmo = setTimeout(() => { if (!ok) { estado("painel-erro"); } }, 25000);
  corpo.append(ifr);
}
function abrir(btn, m) {
  abridor = btn;
  if (ifr && ifr.dataset.chave !== m.chave) { ifr.remove(); ifr = null; }
  preparar(m);
  if (typeof dlg.showModal === "function") dlg.showModal(); else dlg.setAttribute("open", "");
  document.body.classList.add("no-scroll");
  const c = consent();
  if (c && c.midia) { if (!ifr) carregar(); else { estado(null); ifr.hidden = false; } }
  else { if (ifr) { ifr.remove(); ifr = null; } estado("painel-consent"); $("[data-m-consent]").textContent = c ? "Você recusou conteúdos de terceiros nas preferências de cookies. Para ver aqui, permita esse tipo de conteúdo." : "Para ver aqui, é preciso permitir conteúdos incorporados de terceiros."; }
  $("[data-painel-fechar]").focus();
}
function fechar() { if (dlg.open) dlg.close(); }
dlg.addEventListener("close", () => { document.body.classList.remove("no-scroll"); clearTimeout(tmo); if (abridor && document.contains(abridor)) abridor.focus(); });
document.addEventListener("click", (ev) => {
  const b = ev.target.closest("[data-painel]"); if (b) { abrir(b, PAINEL); return; }
  const a = ev.target.closest("a[data-album]");
  if (a && !ev.ctrlKey && !ev.metaKey && !ev.shiftKey) { ev.preventDefault(); abrir(a, ALBUM(a)); }
});
$("[data-painel-fechar]").addEventListener("click", fechar);
dlg.addEventListener("click", (ev) => { if (ev.target === dlg) fechar(); });
$("[data-painel-tentar]").addEventListener("click", carregar);
$("[data-painel-permitir]").addEventListener("click", () => { salvarConsent(true, false); carregar(); });
