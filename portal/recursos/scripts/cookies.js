/* ---------- Consentimento de cookies (RF43) ----------
   Categorias: Necessários e Conteúdo incorporado de terceiros (Power BI, Flickr e YouTube).
   Sem cookies de métricas. A escolha fica no navegador. */
const ck = $("#cookie"), ckPrefs = $("#cookie-prefs");
const ckBtn = (n) => $(`[data-cookie="${n}"]`, ck);
function ckShow() {
  ck.hidden = false; document.body.classList.add("has-cookie");
  const saved = consent(); if (saved) $("#ck-midia").checked = !!saved.midia;
}
function salvarConsent(midia, avisar = true) {
  const v = { midia, data: new Date().toISOString(), versao: "fase1" };
  try { localStorage.setItem("mbe-consent", JSON.stringify(v)); } catch {}
  ck.hidden = true; ckPrefs.hidden = true; document.body.classList.remove("has-cookie");
  ckBtn("salvar").hidden = true; ckBtn("configurar").setAttribute("aria-expanded", "false");
  if (avisar) notify("Preferências salvas", `Conteúdo incorporado de terceiros: ${midia ? "permitido" : "recusado"}. Você pode mudar em "Preferências de cookies", no rodapé.`);
}
ckBtn("aceitar").addEventListener("click", () => salvarConsent(true));
ckBtn("recusar").addEventListener("click", () => salvarConsent(false));
ckBtn("configurar").addEventListener("click", () => {
  const open = ckPrefs.hidden;
  ckPrefs.hidden = !open; ckBtn("salvar").hidden = !open;
  ckBtn("configurar").setAttribute("aria-expanded", String(open));
  if (open) $("#ck-midia").focus();
});
ckBtn("salvar").addEventListener("click", () => salvarConsent($("#ck-midia").checked));
$$('[data-cookie="abrir"]').forEach((b) => b.addEventListener("click", () => { ckShow(); ckPrefs.hidden = false; ckBtn("salvar").hidden = false; ckBtn("configurar").setAttribute("aria-expanded", "true"); $("#ck-midia").focus(); }));
if (!consent()) ckShow();
