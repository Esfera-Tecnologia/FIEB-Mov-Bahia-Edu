/* Base comum: atalhos, configuração e pequenos utilitários.
   Os arquivos desta pasta são unidos pelo build, na ordem de SCRIPTS (gerador/recursos.py), dentro de uma única
   função. Cada um só age se o elemento dele existir na página. */
const $ = (s, c = document) => c.querySelector(s);
const $$ = (s, c = document) => [...c.querySelectorAll(s)];
const root = document.documentElement;
const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
const animOn = () => root.classList.contains("js-anim");
/* Configuração gravada pelo build na página (JSON, não executável): base, painel, contato, versão dos arquivos */
const CFG = JSON.parse($("#config-portal").textContent);
window.__mbeReady = true;
root.classList.add("js");

/* ---------- Utilitários ---------- */
const normz = (s) => String(s).normalize("NFD").replace(/[̀-ͯ]/g, "").toLowerCase().trim();
const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
/* Escolha de cookies guardada no navegador */
const consent = () => { try { return JSON.parse(localStorage.getItem("mbe-consent") || "null"); } catch { return null; } };

/* ---------- Aviso discreto (toast) ---------- */
const toast = $("#toast");
let toastTimer;
function notify(title, text) {
  toast.hidden = true; toast.innerHTML = "";
  const b = document.createElement("b"); b.textContent = title; toast.append(b);
  if (text) toast.append(document.createTextNode(text));
  requestAnimationFrame(() => { toast.hidden = false; });
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => { toast.hidden = true; }, 6000);
}
document.addEventListener("keydown", (ev) => { if (ev.key === "Escape" && !toast.hidden) toast.hidden = true; });

/* ---------- Helpers de abrir/fechar com transição ---------- */
function show(el) { el.hidden = false; requestAnimationFrame(() => requestAnimationFrame(() => el.classList.add("is-open"))); }
function hide(el, ms = 200) {
  el.classList.remove("is-open");
  const done = () => { if (!el.classList.contains("is-open")) el.hidden = true; };
  if (reduceMotion) done(); else setTimeout(done, ms);
}
