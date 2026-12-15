#!/usr/bin/env python3
"""Fase 1 (Documento de Requisitos v1.2) — gera as páginas do protótipo.

Entrada
  src/layout.html            cabeçalho, rodapé, janela do Painel, cookies (partials comuns)
  src/pages/*.html           conteúdo (<main>) de cada página, com metadados em <!-- @pagina {...} -->
  data/navegacao.json        menu (fonte única) — rota sugerida em produção e arquivo do protótipo
  data/config.json           Painel, Bahia, PAR, encontros, Prêmio, integrantes
  data/municipios-ica.json   planilha CNCA_2025 (tools/importar_cnca.py)
  data/politica-privacidade.json  PL-CORP.001 v02 (tools/importar_politica.py)
Saída
  *.html na raiz, assets/data/*.js (dados), docs/rotas.md
Links: nas páginas, escreva a rota de produção (href="/acoes/premio"); o build troca pelo
arquivo do protótipo e falha se a rota não existir na Fase 1 (RN15).
Uso: python3 build.py
"""
import json, html, pathlib, re, sys, datetime
from collections import Counter

ROOT = pathlib.Path(__file__).parent
sys.path.insert(0, str(ROOT / "tools"))
import geo

e = html.escape
nav = json.loads((ROOT / "data/navegacao.json").read_text(encoding="utf-8"))
CONFIG = json.loads((ROOT / "data/config.json").read_text(encoding="utf-8"))
ICA = json.loads((ROOT / "data/municipios-ica.json").read_text(encoding="utf-8"))
POL = json.loads((ROOT / "data/politica-privacidade.json").read_text(encoding="utf-8"))
MUNS = ICA["municipios"]
BY_COD = {m["c"]: m for m in MUNS}

CHEV = '<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'
EXT = '<svg class="ico-ext" aria-hidden="true" viewBox="0 0 24 24" width="14" height="14"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="visually-hidden"> (abre em nova aba)</span>'

# ------------------------------------------------------------------ rotas
ROTA2ARQ, ARQ2CRUMB, SEQ = {}, {}, []
def _rotas(items, path, seq):
    for it in items:
        if it.get("url"):
            ROTA2ARQ[it["url"]] = it.get("arquivo", "index.html")
            ARQ2CRUMB[it.get("arquivo", "index.html")] = path + [(it["label"], it.get("arquivo"))]
            if seq and it.get("arquivo") not in (None, "index.html"): SEQ.append((it["label"], it["arquivo"]))
        _rotas(it.get("filhos", []), path + [(it["label"], it.get("arquivo"))], seq)
_rotas(nav["principal"], [], True); _rotas(nav["rodape"], [("Rodapé", None)], False)
ROTA2ARQ["/"] = "index.html"

def breadcrumb(arq):
    c = [("Início", "index.html")] + ARQ2CRUMB.get(arq, [])
    li = []
    c = [x for x in c if x[0] != "Rodapé"]
    for k, (lab, a) in enumerate(c):
        if k == len(c) - 1: li.append(f'<li aria-current="page">{e(lab)}</li>')
        elif a: li.append(f'<li><a href="{a}">{e(lab)}</a></li>')
        else: li.append(f"<li>{e(lab)}</li>")
    return f'<nav class="breadcrumb" aria-label="Você está em"><ol>{"".join(li)}</ol></nav>'

def sequencia(arq):
    nomes = [a for _, a in SEQ]
    if arq not in nomes: return ""
    i = nomes.index(arq)
    ant = SEQ[i - 1] if i > 0 else ("Página inicial", "index.html")
    prox = SEQ[i + 1] if i + 1 < len(SEQ) else None
    sec = lambda a: ARQ2CRUMB[a][0][0] if a in ARQ2CRUMB else ""
    h = '<nav class="pg-seq" aria-label="Continue no caderno"><div class="wrap pg-seq__in">'
    h += f'<a class="pg-seq__ant" href="{ant[1]}" rel="prev"><span class="hand">página anterior</span><b>{e(ant[0])}</b></a>'
    if prox: h += f'<a class="pg-seq__prox" href="{prox[1]}" rel="next"><span class="hand">próxima página</span><b>{e(prox[0])}</b><small>{e(sec(prox[1]))}</small></a>'
    return h + "</div></nav>"

def link(it, atual):
    cur = ' aria-current="page"' if it.get("arquivo") == atual else ""
    return f'<a href="{e(it["arquivo"])}"{cur}>{e(it["label"])}</a>'

def contem(top, atual):
    def w(items): return any(i.get("arquivo") == atual or w(i.get("filhos", [])) for i in items)
    return w(top.get("filhos", []))

def l2_list(children, atual, ind):
    out = []
    for c in children:
        s = f'{ind}<li class="nav-l2">{link(c, atual)}'
        if c.get("filhos"):
            s += '<ul class="nav-l3">' + "".join(f'<li>{link(g, atual)}</li>' for g in c["filhos"]) + "</ul>"
        out.append(s + "</li>")
    return "\n".join(out)

def nav_desktop(atual):
    L = ['<ul class="nav-l1">']
    for i, top in enumerate(nav["principal"]):
        if top.get("menu") is False: continue
        if "filhos" not in top:
            cur = ' aria-current="page"' if atual == "index.html" else ""
            L.append(f'  <li><a class="nav-l1__link" href="index.html"{cur}>{e(top["label"])}</a></li>')
            continue
        mid, ativo = f"mega-{i}", " is-section" if contem(top, atual) else ""
        L.append(f'  <li><button type="button" class="nav-l1__btn{ativo}" aria-expanded="false" aria-controls="{mid}">{e(top["label"])}{CHEV}</button>')
        L.append(f'    <div class="mega" id="{mid}" hidden><div class="wrap mega__inner">')
        L.append(f'      <div class="mega__intro"><h2>{e(top["label"])}</h2><p>{e(top.get("descricao", ""))}</p></div>')
        L.append('      <ul class="mega__cols">' + "\n" + l2_list(top["filhos"], atual, "        ") + "\n      </ul></div></div></li>")
    return "\n".join(L + ["</ul>"])

def nav_mobile(atual):
    L = ['<ul class="m-l1">']
    for i, top in enumerate(nav["principal"]):
        if top.get("menu") is False: continue
        if "filhos" not in top:
            cur = ' aria-current="page"' if atual == "index.html" else ""
            L.append(f'  <li><a class="m-l1__link" href="index.html"{cur}>{e(top["label"])}</a></li>')
            continue
        sid, ativo = f"msub-{i}", " is-section" if contem(top, atual) else ""
        L.append(f'  <li><button type="button" class="m-l1__btn{ativo}" aria-expanded="{'true' if ativo else 'false'}" aria-controls="{sid}">{e(top["label"])}{CHEV}</button>')
        L.append(f'    <div class="m-sub" id="{sid}"{'' if ativo else ' hidden'}><ul>' + "\n" + l2_list(top["filhos"], atual, "      ") + "\n    </ul></div></li>")
    return "\n".join(L + ["</ul>"])

def footer_map(atual):
    cols = []
    for top in nav["principal"]:
        if "filhos" not in top: continue
        items = []
        for c in top["filhos"]:
            s = f"<li>{link(c, atual)}"
            if c.get("filhos"):
                s += "<ul>" + "".join(f"<li>{link(g, atual)}</li>" for g in c["filhos"]) + "</ul>"
            items.append(s + "</li>")
        cols.append(f'<div class="f-col"><h2>{e(top["label"])}</h2><ul>{"".join(items)}</ul></div>')
    return "\n".join(cols)

def footer_legal(atual):
    return "\n".join(f"<li>{link(it, atual)}</li>" for it in nav["rodape"])

# ------------------------------------------------------------------ dados
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"]
MES3 = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
hoje = datetime.date.fromisoformat(CONFIG["atualizado_em"])
def dlong(iso):
    d = datetime.date.fromisoformat(iso); return f"{d.day} de {MESES[d.month - 1]} de {d.year}"
ctx = {
    "ica_ba": CONFIG["bahia"]["ica"], "ica_ano": CONFIG["bahia"]["ano"], "ranking": CONFIG["bahia"]["ranking"],
    "dist_meta": 80 - CONFIG["bahia"]["ica"],
    "sem_resultado": 417 - len([m for m in MUNS if m.get("nv") is not None]),
    "atualizado_br": hoje.strftime("%d/%m/%Y"),
    "hoje_extenso": f"{hoje.day} de {MESES[hoje.month - 1]} de {hoje.year}",
}

geo_muns, GW, GH = geo.municipios(520, tol=0.006)
contorno, _, _ = geo.outline(520)
NOME2COD = {geo.norm(g["nome"]): int(g["cod"]) for g in geo_muns}
COD2NOME = {int(g["cod"]): g["nome"] for g in geo_muns}
ALIAS = {"muquem do sao francisco": "muquem de sao francisco"}
def geo_cod(n):
    k = ALIAS.get(geo.norm(n), geo.norm(n))
    if k not in NOME2COD: raise KeyError(n)
    return NOME2COD[k]

NIVEIS = [(0, "Abaixo do nível 1", "até 40%"), (1, "Nível 1", "40% a 50%"), (2, "Nível 2", "50% a 60%"),
          (3, "Nível 3", "60% a 70%"), (4, "Nível 4", "70% a 80%"), (5, "Nível 5", "acima de 80%")]
def mapa_niveis():
    ps = []
    for g in geo_muns:
        m = BY_COD.get(int(g["cod"]))
        cls = f"nv{m['nv']}" if m and m["nv"] is not None else "nd"
        ps.append(f'<path d="{g["d"]}" class="{cls}" data-cod="{g["cod"]}"><title>{e(g["nome"])}</title></path>')
    return (f'<svg class="mapa-nivel__svg" id="mapa-niveis" viewBox="0 0 {GW:.0f} {GH:.0f}" role="img" '
            f'aria-label="Mapa dos municípios da Bahia coloridos pelo nível no ICA {ctx["ica_ano"]}. A legenda traz a quantidade de municípios em cada nível. Para escolher um município pelo teclado, use o campo de busca.">'
            f'<g id="mapa-muns">{"".join(ps)}</g><path class="mapa-nivel__contorno" d="{contorno}"/></svg>')
def legenda_niveis():
    cnt = Counter(m["nv"] for m in MUNS)
    li = [f'<li><i class="nv{k}" aria-hidden="true"></i><span>{e(t)} <small>({e(f)})</small></span><b>{cnt.get(k, 0)}</b></li>' for k, t, f in NIVEIS]
    sem = len(geo_muns) - len([g for g in geo_muns if int(g["cod"]) in BY_COD])
    li.append(f'<li><i class="nd" aria-hidden="true"></i><span>Sem resultados</span><b>{sem}</b></li>')
    assert sum(cnt.values()) + sem == 417
    return "".join(li)

PAR = CONFIG["par_municipios"]
def mapa_par(w=300, grande=False):
    alvo = {geo_cod(n) for n in PAR}
    mg, mw, mh = geo.municipios(w, tol=0.01 if w <= 300 else 0.006)
    c, _, _ = geo.outline(w)
    assert len([g for g in mg if int(g["cod"]) in alvo]) == 31
    ps = "".join(f'<path d="{g["d"]}"{(" class=\"par\" tabindex=\"0\" data-cod=\"" + str(g["cod"]) + "\"") if (grande and int(g["cod"]) in alvo) else (" class=\"par\"" if int(g["cod"]) in alvo else "")}><title>{e(g["nome"])}</title></path>' for g in mg)
    leg = '' if grande else '<p class="mapa-par__leg"><i aria-hidden="true"></i>31 municípios do PAR em 2026</p>'
    return (f'<svg class="mapa-par{" mapa-par--grande" if grande else ""}" viewBox="0 0 {mw:.0f} {mh:.0f}" role="img" aria-label="Mapa da Bahia com os 31 municípios do PAR em 2026: {e(", ".join(PAR))}.">'
            f'<g>{ps}</g><path class="mapa-par__contorno" d="{c}"/></svg>{leg}')
def par_lista():
    return "".join(f'<li><button type="button" data-par="{geo_cod(n)}">{e(n)}</button></li>' for n in PAR)

def encontros_datas():
    return "".join(f'<li><b>{x["data"][8:10]} {MES3[int(x["data"][5:7]) - 1]}</b> {e(x["cidade"])}</li>' for x in CONFIG["encontros"])

def encontros_tabela():
    rows = []
    for x in CONFIG["encontros"]:
        d = datetime.date.fromisoformat(x["data"])
        foto = x.get("foto")
        fig = (f'<img src="assets/img/fotos/{foto["arquivo"]}" alt="{e(foto["alt"])}" width="320" height="213" loading="lazy">' if foto
               else f'<span class="foto-pend" data-note="Foto de destaque do encontro de {e(x["cidade"])} a selecionar no álbum do Flickr (RN04)." data-note-type="provisorio">Foto a selecionar no álbum</span>')
        rows.append(
            f'<tr data-data="{x["data"]}" data-municipio="{e(geo.norm(x["cidade"]))}" data-participantes="{x["participantes"]}">'
            f'<td class="enc__foto">{fig}</td>'
            f'<th scope="row" class="enc__mun">{e(x["cidade"])}</th>'
            f'<td class="enc__data"><span class="hand">{d.day:02d}/{d.month:02d}</span><span class="visually-hidden"> de 2026</span></td>'
            f'<td class="enc__local">{e(x["local"])}</td>'
            f'<td class="enc__part"><b>{x["participantes"]}</b> <span class="enc__rot">participantes</span></td>'
            f'<td class="enc__album"><a href="{e(x["album"])}" data-album="{e(x["album"].rstrip("/").rsplit("/", 1)[-1])}" data-album-titulo="Encontro territorial de {e(x["cidade"])} — {d.day:02d}/{d.month:02d}/{d.year}" aria-haspopup="dialog">Ver álbum de fotos</a></td></tr>')
    return "\n".join(rows)

def premio_lista(nomes):
    return "".join(f'<li data-cod="{geo_cod(n)}">{e(n)}</li>' for n in nomes)

def logos(grade=False):
    out = []
    for it in CONFIG["integrantes"]:
        nome, arq, papel = it["nome"], it.get("logo"), it.get("papel") or "Membro"  # legenda "Membro" nos demais (sugestão de 07/12, aprovada em 15/12/2026)
        if grade:
            tag = f'<p class="integ__papel">{e(papel)}</p>' if papel else ""
            vis = (f'<img src="assets/img/logos/{arq}" alt="{e(nome)}" loading="lazy">' if arq
                   else f'<span class="integ__semlogo" data-note="Logo autorizada a enviar (RN07). Até lá, aparece o nome por extenso." data-note-type="provisorio" aria-hidden="true">{e(it.get("curto", nome))}</span>')
            out.append(f'<li class="integ"><div class="integ__logo">{vis}</div>{tag}<p class="integ__nome">{e(nome)}</p></li>')
        else:
            tag = f'<em class="logos__papel">{e(papel)}</em>' if papel else ""
            if arq:
                alta = " logos__item--tall" if it.get("alta") else ""
                out.append(f'          <li class="logos__item{alta}">{tag}<img src="assets/img/logos/{arq}" alt="{e(nome)}" decoding="async"></li>')
            else:
                out.append(f'          <li class="logos__item logos__item--text">{tag}<b>{e(nome)}</b></li>')
    return "\n".join(out)

def politica():
    bl, H, toc, i = POL["blocos"], [], [], 0
    lab = re.compile(r"^([^:;.]{2,70}):\s+(.+)$")
    def li_txt(t):
        m = lab.match(t)
        return f"<strong>{e(m.group(1))}:</strong> {e(m.group(2))}" if m else e(t)
    while i < len(bl):
        tipo, txt, extra = bl[i]
        if tipo == "h2":
            n = extra; titulo = txt.split(". ", 1)[1].rstrip(":")
            toc.append(f'<li><a href="#pol-{n}"><span class="hand">{n}.</span> {e(titulo.capitalize().replace("(si)", "(SI)").replace("fieb", "FIEB"))}</a></li>')
            H.append(f'<h2 id="pol-{n}" class="pol__h2"><span class="hand" aria-hidden="true">{n}.</span> {e(titulo)}</h2>'); i += 1
        elif tipo == "h3":
            H.append(f'<h3 class="pol__h3">{e(txt)}</h3>'); i += 1
        elif tipo == "p":
            H.append(f'<p>{("<strong>" + e(extra) + "</strong> ") if extra else ""}{e(txt)}</p>'); i += 1
        elif tipo == "quote":
            H.append(f'<blockquote class="pol__citacao"><p>{e(txt)}</p></blockquote>'); i += 1
        else:
            kind = extra; tag = "ol" if kind == "ol" else "ul"; items = []
            while i < len(bl) and bl[i][0] in ("li", "li2") and (bl[i][0] == "li2" or bl[i][2] == kind):
                if bl[i][0] == "li2" and items: items[-1][1].append(e(bl[i][1]))
                else: items.append([li_txt(bl[i][1]), []])
                i += 1
            lis = "".join(f'<li>{t}{"<ul>" + "".join(f"<li>{x}</li>" for x in sub) + "</ul>" if sub else ""}</li>' for t, sub in items)
            H.append(f'<{tag} class="pol__lista"{" type=\"a\"" if tag == "ol" else ""}>{lis}</{tag}>')
    return "\n".join(H), "".join(toc)

POL_CORPO, POL_TOC = politica()
INSTA = CONFIG.get("instagram_url") or ""
INSTA_H = (INSTA.rstrip("/").rsplit("/", 1)[-1] if INSTA else "")
COMP_INSTA = {
    "INSTA_FOOTER": (f'<p class="site-footer__contact"><a href="{e(INSTA)}" target="_blank" rel="noopener">Instagram @{e(INSTA_H)}{EXT}</a></p>' if INSTA else ""),
    "INSTA_CTA": (f'<a class="insta-cta" href="{e(INSTA)}" target="_blank" rel="noopener"><svg class="insta-cta__ico" aria-hidden="true" viewBox="0 0 24 24" width="26" height="26"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg><span><small>Siga no Instagram</small><b>@{e(INSTA_H)}</b></span>{EXT}</a>' if INSTA else ""),
    "INSTA_LI": (f'<li><span>Instagram</span><a href="{e(INSTA)}" target="_blank" rel="noopener">@{e(INSTA_H)}{EXT}</a></li>' if INSTA else ""),
}
COMP = {
    "MAPA_NIVEIS": mapa_niveis(), "LEGENDA_NIVEIS": legenda_niveis(), "MAPA_PAR": mapa_par(),
    "MAPA_PAR_GRANDE": mapa_par(440, grande=True), "PAR_LISTA": par_lista(),
    "ENCONTROS": encontros_datas(), "ENCONTROS_TABELA": encontros_tabela(),
    "LOGOS": logos(), "LOGOS_GRADE": logos(grade=True),
    "POL_CORPO": POL_CORPO, "POL_TOC": POL_TOC, "POL_TITULO": e(POL["titulo"]), "POL_CODIGO": POL["codigo"],
    "POL_VERSAO": POL["versao"], "POL_APROVACAO": datetime.date.fromisoformat(POL["aprovacao"]).strftime("%d/%m/%Y"),
    "POL_APROVADO_POR": e(POL["aprovado_por"]),
}
COMP.update(COMP_INSTA)

# Redes sociais como ícones (15/12/2026): só as que têm endereço em config.json → redes
ICO_REDE = {
    "instagram": '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/>',
    "youtube": '<rect x="2.5" y="5.5" width="19" height="13" rx="4" fill="none" stroke="currentColor" stroke-width="2"/><path d="M10 9v6l5-3z" fill="currentColor"/>',
    "facebook": '<path d="M14 8h2.5V4.5H14c-2.5 0-4 1.6-4 4V11H7.5v3.5H10V21h3.5v-6.5H16l.5-3.5h-3V8.8c0-.5.3-.8.5-.8z" fill="currentColor"/>',
    "linkedin": '<rect x="3" y="3" width="18" height="18" rx="3" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7.5 10.5v6M7.5 7.6v.1M11 16.5v-6M11 13c0-1.6 1-2.6 2.4-2.6s2.1 1 2.1 2.6v3.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "tiktok": '<path d="M14 3v11.5a3.5 3.5 0 1 1-3.5-3.5M14 3c.4 2.6 2.2 4.3 5 4.5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    "x": '<path d="M4 4l16 16M20 4L4 20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
}
REDES = [r for r in CONFIG.get("redes", []) if r.get("url") and r.get("rede") in ICO_REDE]
def redes_html(cls):
    if not REDES: return ""
    li = "".join(f'<li><a href="{e(r["url"])}" target="_blank" rel="noopener" aria-label="{e(r["nome"])} do Movimento (abre em nova aba)" title="{e(r["nome"])}"><svg aria-hidden="true" viewBox="0 0 24 24" width="22" height="22">{ICO_REDE[r["rede"]]}</svg></a></li>' for r in REDES)
    return f'<ul class="redes {cls}" aria-label="Redes sociais do Movimento">{li}</ul>'
COMP["REDES_FOOTER"] = redes_html("redes--footer")
COMP["REDES"] = redes_html("redes--claro")
for ano, ed in CONFIG["premio"].items():
    for cat, nomes in ed["categorias"].items():
        COMP[f"PREMIO_{ano}_{geo.norm(cat).replace(' ', '_').upper()}"] = premio_lista(nomes)

# ------------------------------------------------------------------ dados para o navegador (assets/data)
def js_data(nome, var, valor):
    (ROOT / "assets/data" / nome).write_text(f"window.{var} = " + json.dumps(valor, ensure_ascii=False, separators=(",", ":")) + ";\n", encoding="utf-8")
(ROOT / "assets/data").mkdir(parents=True, exist_ok=True)
js_data("centros.js", "MBE_CENTROS", [[int(g["cod"]), g["nome"], round(g["lonlat"][0], 3), round(g["lonlat"][1], 3)] for g in geo_muns])
js_data("ica.js", "MBE_ICA", {"fonte": ICA["fonte"], "ano": ICA["ano"], "m": MUNS + [{"c": c, "n": n, "sem": True} for c, n in COD2NOME.items() if c not in BY_COD]})
CONFIG_JS = {"painelUrl": CONFIG["painel_url"], "painelPublicado": CONFIG["painel_publicado"], "atualizado": ctx["atualizado_br"],
             "par": [geo_cod(n) for n in PAR], "encontros": [[geo_cod(x["cidade"]), x["cidade"], x["data"]] for x in CONFIG["encontros"]],
             "premio": {ano: {cat: [geo_cod(n) for n in lst] for cat, lst in ed["categorias"].items()} for ano, ed in CONFIG["premio"].items()}}

# ------------------------------------------------------------------ páginas
LAYOUT = (ROOT / "src/layout.html").read_text(encoding="utf-8")
SCRIPTS = {"ica": '<script src="assets/data/ica.js" defer></script>\n'}
META = re.compile(r"<!--\s*@pagina\s*(\{.*?\})\s*-->", re.S)

def resolve_links(txt, arq):
    def r(m):
        rota = m.group(1)
        if rota not in ROTA2ARQ: raise SystemExit(f"RN15: {arq} aponta para rota inexistente na Fase 1: {rota}")
        return f'href="{ROTA2ARQ[rota]}"'
    txt = re.sub(r'href="(/[^"#]*)"', r, txt)
    return txt.replace(" data-pending", "")

def fill(txt, arq):
    for k, v in COMP.items(): txt = txt.replace("{{" + k + "}}", v)
    def r(m):
        k = m.group(1)
        if k not in ctx: raise KeyError(f"{arq}: {{{{{k}}}}}")
        return str(ctx[k])
    return re.sub(r"\{\{([a-z_]+)\}\}", r, txt)

def texto_busca(main):
    t = re.sub(r"<(script|style|svg|nav)[^>]*>.*?</\1>", " ", main, flags=re.S)
    t = re.sub(r'<[^>]*\bdata-busca="nao"[^>]*>.*?</[a-z0-9]+>', " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()

paginas, indice = [], []
for f in sorted((ROOT / "src/pages").glob("*.html")):
    src = f.read_text(encoding="utf-8")
    meta = json.loads(META.search(src).group(1))
    main = META.sub("", src, count=1).strip()
    arq = meta["arquivo"]
    main = resolve_links(fill(main, arq), arq)
    paginas.append((meta, main))
    crumb = [l for l, _ in ARQ2CRUMB.get(arq, [("Home", None)])]
    if arq != "index.html":
        main = main.replace("{{BREADCRUMB}}", breadcrumb(arq)).replace("{{SECAO}}", e(crumb[0]))
        seq = sequencia(arq)
        if seq: main = main.replace("</main>", seq + "\n</main>")
        paginas[-1] = (meta, main)
        indice.append({"t": meta.get("busca_titulo", crumb[-1]), "s": " › ".join(crumb[:-1]) or "Home", "f": arq, "x": texto_busca(main)})
js_data("busca.js", "MBE_BUSCA", indice)

ROTAS_JS = {r: {"nome": " › ".join(l for l, _ in ARQ2CRUMB.get(a, [("Home", None)])), "arquivo": a} for r, a in ROTA2ARQ.items()}
def render(meta, main):
    arq = meta["arquivo"]
    out = LAYOUT
    out = out.replace("{{NAV_DESKTOP}}", nav_desktop(arq)).replace("{{NAV_MOBILE}}", nav_mobile(arq))
    out = out.replace("{{FOOTER_MAP}}", footer_map(arq)).replace("{{FOOTER_LEGAL}}", footer_legal(arq))
    out = out.replace("{{PG_TITULO}}", e(meta["titulo"])).replace("{{PG_DESCRICAO}}", e(meta["descricao"]))
    out = out.replace("{{CUR_FALE}}", ' aria-current="page"' if arq == "fale-conosco.html" else "")
    out = out.replace("{{SCRIPTS_PAGINA}}", "".join(SCRIPTS[d] for d in meta.get("dados", [])))
    out = out.replace("{{ROTAS_JSON}}", json.dumps(ROTAS_JS, ensure_ascii=False))
    out = out.replace("{{CONFIG_JSON}}", json.dumps(CONFIG_JS, ensure_ascii=False))
    out = resolve_links(fill(out, arq), arq)
    if meta.get("sem_faixa_logos"):
        i = out.index("<!-- @partial: Quem faz parte"); j = out.index("</section>", i) + len("</section>")
        out = out[:i] + f"<!-- Quem faz parte: omitida nesta página, que já traz a grade completa das {len(CONFIG['integrantes'])} instituições (RF13) -->" + out[j:]
    out = out.replace("{{MAIN}}", main)
    out = out.replace('<body>', f'<body data-pagina="{arq[:-5]}">', 1)
    assert "{{" not in out, (arq, re.findall(r"\{\{[^}]+\}\}", out)[:3])
    return out
for meta, main in paginas:
    (ROOT / meta["arquivo"]).write_text(render(meta, main), encoding="utf-8")

# ------------------------------------------------------------------ v3: nova página inicial (em preparação)
# Gera o site inteiro em v3/: as páginas internas são as mesmas da raiz; muda só a home.
#   v3/index.html   → capa variação A ("Onde o Movimento esteve": mapa com os encontros + faixa de fotos)
#   v3/index-b.html → capa variação B (proposta da reunião de 11/12: carrossel à esquerda, mapa + busca à direita)
# O resto da home v3 = seções da home atual a partir do Desafio, sem a Lição 1 (foi para a capa) e sem a Lição 4.
import shutil
IDX = (ROOT / "src/pages/index.html").read_text(encoding="utf-8")
def _entre(txt, ini, fim, incl_fim=True):
    i = txt.index(ini); j = txt.index(fim, i)
    return txt[i:j + (len(fim) if incl_fim else 0)]
FOTOS_ENC = {
    "Juazeiro": ("encontro-territorial-juazeiro-2026.jpg", "Auditório com gestores e profissionais da educação durante o encontro territorial em Juazeiro", "Ivan Cruz/Coperphoto/Sistema FIEB"),
    "Feira de Santana": ("encontro-territorial-feira-de-santana-2026.jpg", "Participantes do encontro territorial em Feira de Santana acompanham uma palestra", "Sergio Pedreira/Coperphoto/Sistema FIEB"),
}
def mapa_niveis_enc():
    pins = []
    for k, x in enumerate(CONFIG["encontros"], 1):
        cod = geo_cod(x["cidade"]); g = next(g for g in geo_muns if int(g["cod"]) == cod); cx, cy = g["c"]
        pins.append(f'<g class="enc-pin" data-enc="{k}" tabindex="0" role="button" aria-label="{k}. Encontro territorial em {e(x["cidade"])}, {dlong(x["data"])}. Destaca a foto na faixa abaixo.">'
                    f'<circle class="enc-pin__hit" cx="{cx:.1f}" cy="{cy:.1f}" r="40"/><circle class="enc-pin__c" cx="{cx:.1f}" cy="{cy:.1f}" r="17"/>'
                    f'<text class="enc-pin__n" x="{cx:.1f}" y="{cy:.1f}" text-anchor="middle" dominant-baseline="central">{k}</text></g>')
    return mapa_niveis().replace("</svg>", f'<g id="mapa-encontros">{"".join(pins)}</g></svg>', 1)
def enc_faixa():
    li = []
    for k, x in enumerate(CONFIG["encontros"], 1):
        d = datetime.date.fromisoformat(x["data"]); alb = x["album"].rstrip("/").rsplit("/", 1)[-1]
        f = FOTOS_ENC.get(x["cidade"])
        foto = (f'<img src="assets/img/fotos/{f[0]}" alt="{e(f[1])}" width="320" height="213" loading="lazy">' if f
                else f'<span class="pola__pend" data-note="Foto do encontro de {e(x["cidade"])} a selecionar no álbum do Flickr (atividade da Valma)." data-note-type="provisorio">Foto a selecionar</span>')
        cred = ""
        li.append(f'<li class="pola" data-enc="{k}"><a href="{e(x["album"])}" data-album="{alb}" data-album-titulo="Encontro territorial em {e(x["cidade"])} — fotos" aria-haspopup="dialog">'
                  f'<span class="pola__n" aria-hidden="true">{k}</span><span class="pola__foto">{foto}</span>'
                  f'<span class="pola__leg"><b>{e(x["cidade"])}</b> {d.day} {MES3[d.month - 1]}</span>{cred}'
                  f'<span class="visually-hidden">: abrir o álbum de fotos</span></a></li>')
    return "".join(li)
PARTES = {
    "FORM_MUNICIPIO": _entre(IDX, '<form class="pergunta"', "</form>"),
    "MAPA_TIP": _entre(IDX, '<div class="mapa-nivel__tip capa__tip"', "\n    </figure>", False),
    "ARCO": re.search(r'<svg class="arc-divider.*?</svg>', IDX, re.S).group(0),
    "ALBUM": _entre(IDX, '<div class="album about__album"', "\n\n  </div>\n</section>", False).replace("album about__album", "album capa3__album"),
    "MAPA_NIVEIS_ENC": mapa_niveis_enc(), "ENC_FAIXA": enc_faixa(),
}
RESTO = _entre(IDX, "<!-- @section: folha do município", "</main>", False)
for rot in ("Lição 1", "Lição 4"):
    RESTO = re.sub(r"<!-- @section: " + rot + r".*?(?=<!-- @section:)", "", RESTO, flags=re.S)
for de, para in (("Lição 2<", "Lição 1<"), ("Lição 3<", "Lição 2<"), ("Lição 5<", "Lição 3<")):
    RESTO = RESTO.replace(de, para)
def home_v3(capa):
    txt = (ROOT / "src/v3" / capa).read_text(encoding="utf-8")
    for k, v in PARTES.items(): txt = txt.replace("{{" + k + "}}", v)
    main = '<main id="conteudo" tabindex="-1">\n\n' + txt + "\n" + RESTO + "</main>"
    return resolve_links(fill(main, "index.html"), "index.html")
V3 = ROOT / "v3"
if V3.exists(): shutil.rmtree(V3)
V3.mkdir(); shutil.copytree(ROOT / "assets", V3 / "assets")
V3CSS = '<link rel="stylesheet" href="assets/css/v3.css">\n</head>'
for meta, main in paginas:
    corpo = home_v3("capa-a.html") if meta["arquivo"] == "index.html" else main
    (V3 / meta["arquivo"]).write_text(render(meta, corpo).replace("</head>", V3CSS, 1), encoding="utf-8")
    if meta["arquivo"] == "index.html":
        (V3 / "index-b.html").write_text(render(meta, home_v3("capa-b.html")).replace("</head>", V3CSS, 1), encoding="utf-8")

# ------------------------------------------------------------------ docs/rotas.md
md = ["# Rotas da Fase 1 — gerado por build.py a partir de data/navegacao.json", "",
      "Fonte: Documento de Requisitos Fase 1 v1.2, seção 3.1. Itens das Fases 2 e 3 não aparecem (RN15).", "",
      "| Item | Rota em produção | Arquivo do protótipo |", "|---|---|---|"]
def walk(items, depth):
    for it in items:
        md.append(f"| {'&nbsp;&nbsp;' * depth}{it['label']} | `{it.get('url', '—')}` | `{it.get('arquivo', '—')}` |")
        walk(it.get("filhos", []), depth + 1)
walk(nav["principal"], 0); walk(nav["rodape"], 0)
(ROOT / "docs/rotas.md").write_text("\n".join(md) + "\n", encoding="utf-8")
print("ok:", len(paginas), "páginas ·", len(indice), "no índice da busca ·", len(MUNS), "municípios no ICA")
