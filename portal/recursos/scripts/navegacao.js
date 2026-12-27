/* ---------- Links para a própria página (home → topo) ---------- */
document.addEventListener("click", (ev) => {
  const a = ev.target.closest('a[aria-current="page"]');
  if (!a || a.getAttribute("href").includes("#")) return;
  ev.preventDefault();
  closeAllMega(); closeMobile(false);
  window.scrollTo({ top: 0, behavior: reduceMotion ? "auto" : "smooth" });
});

/* ---------- Menu desktop (mega menu) ---------- */
const megaBtns = $$(".nav-l1__btn");
function closeAllMega(except) {
  megaBtns.forEach((b) => {
    if (b === except || b.getAttribute("aria-expanded") !== "true") return;
    b.setAttribute("aria-expanded", "false");
    const p = document.getElementById(b.getAttribute("aria-controls"));
    if (p) hide(p, 180);
  });
}
megaBtns.forEach((btn) => {
  const panel = document.getElementById(btn.getAttribute("aria-controls"));
  btn.addEventListener("click", () => {
    const open = btn.getAttribute("aria-expanded") === "true";
    closeAllMega(btn);
    closeSearch();
    btn.setAttribute("aria-expanded", String(!open));
    if (open) hide(panel, 180); else show(panel);
  });
  btn.addEventListener("keydown", (ev) => {
    if (ev.key === "ArrowDown") {
      ev.preventDefault();
      if (btn.getAttribute("aria-expanded") !== "true") btn.click();
      setTimeout(() => { const first = $("a, [tabindex]", panel); if (first) first.focus(); }, 30);
    }
  });
  panel.addEventListener("keydown", (ev) => { if (ev.key === "Escape") { closeAllMega(); btn.focus(); } });
});
document.addEventListener("click", (ev) => { if (!ev.target.closest(".nav-desktop")) closeAllMega(); });
$(".nav-desktop")?.addEventListener("focusout", (ev) => {
  if (!ev.relatedTarget || !ev.currentTarget.contains(ev.relatedTarget)) closeAllMega();
});
document.addEventListener("keydown", (ev) => {
  if (ev.key !== "Escape") return;
  const open = megaBtns.find((b) => b.getAttribute("aria-expanded") === "true");
  if (open) { closeAllMega(); open.focus(); }
});

/* ---------- Menu mobile ---------- */
const menu = $("#menu-mobile"), scrim = $("#scrim"), btnMenu = $("#btn-menu"), btnClose = $("#btn-menu-fechar");
function openMobile() {
  show(menu); show(scrim);
  btnMenu.setAttribute("aria-expanded", "true");
  document.body.classList.add("no-scroll");
  closeSearch();
  setTimeout(() => btnClose.focus(), 30);
}
function closeMobile(returnFocus = true) {
  if (menu.hidden) return;
  hide(menu, 240); hide(scrim, 240);
  btnMenu.setAttribute("aria-expanded", "false");
  document.body.classList.remove("no-scroll");
  if (returnFocus) btnMenu.focus();
}
btnMenu.addEventListener("click", openMobile);
btnClose.addEventListener("click", () => closeMobile());
scrim.addEventListener("click", () => closeMobile());
menu.addEventListener("keydown", (ev) => {
  if (ev.key === "Escape") { closeMobile(); return; }
  if (ev.key !== "Tab") return;
  const f = $$("a, button", menu).filter((el) => el.offsetParent !== null);
  const first = f[0], last = f[f.length - 1];
  if (ev.shiftKey && document.activeElement === first) { ev.preventDefault(); last.focus(); }
  else if (!ev.shiftKey && document.activeElement === last) { ev.preventDefault(); first.focus(); }
});
$$(".m-l1__btn").forEach((b) => b.addEventListener("click", () => {
  const open = b.getAttribute("aria-expanded") === "true";
  b.setAttribute("aria-expanded", String(!open));
  document.getElementById(b.getAttribute("aria-controls")).hidden = open;
}));
window.matchMedia("(min-width: 1280px)").addEventListener("change", (m) => { if (m.matches) closeMobile(false); });

/* ---------- Submenus também por passagem do mouse (RF04.2) e setas dentro do painel (RF04.3) ---------- */
const hoverOK = window.matchMedia("(hover: hover) and (pointer: fine)");
megaBtns.forEach((btn) => {
  const li = btn.closest("li"), panel = document.getElementById(btn.getAttribute("aria-controls"));
  let t;
  li.addEventListener("mouseenter", () => { if (!hoverOK.matches) return; clearTimeout(t); if (btn.getAttribute("aria-expanded") !== "true") btn.click(); });
  li.addEventListener("mouseleave", () => { if (!hoverOK.matches) return; t = setTimeout(() => { if (btn.getAttribute("aria-expanded") === "true") { btn.setAttribute("aria-expanded", "false"); hide(panel, 180); } }, 220); });
  panel.addEventListener("keydown", (ev) => {
    if (ev.key !== "ArrowDown" && ev.key !== "ArrowUp") return;
    const links = $$("a", panel), i = links.indexOf(document.activeElement);
    if (i < 0) return;
    ev.preventDefault();
    links[(i + (ev.key === "ArrowDown" ? 1 : -1) + links.length) % links.length].focus();
  });
});
