"""Trechos de HTML montados com os dados: mapas, listas do Prêmio, encontros, logos, redes e política.
COMPONENTES liga cada {{NOME}} usado nas páginas ao HTML correspondente."""
import datetime
import html
import re
from collections import Counter

from . import geo
from .dados import C, ICA, MUNICIPIOS, POLITICA, POR_CODIGO, VALORES, data_br

e = html.escape
EXT = '<svg class="ico-ext" aria-hidden="true" viewBox="0 0 24 24" width="14" height="14"><path d="M14 4h6v6M20 4l-9 9M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg><span class="visually-hidden"> (abre em nova aba)</span>'

# ---------------------------------------------------------------- municípios e mapas
TOTAL_BAHIA = 417
_malha, LARGURA, ALTURA = geo.municipios(520, tol=0.006)
_contorno, _, _ = geo.outline(520)
_COD_POR_NOME = {geo.norm(g["nome"]): int(g["cod"]) for g in _malha}
_OUTRA_GRAFIA = {"muquem do sao francisco": "muquem de sao francisco"}

NIVEIS = [(0, "Abaixo do nível 1", "até 40%"), (1, "Nível 1", "40% a 50%"), (2, "Nível 2", "50% a 60%"),
          (3, "Nível 3", "60% a 70%"), (4, "Nível 4", "70% a 80%"), (5, "Nível 5", "acima de 80%")]


def codigo(nome):
    """Código do IBGE a partir do nome; nome fora da malha da Bahia interrompe o build."""
    chave = geo.norm(nome)
    return _COD_POR_NOME[_OUTRA_GRAFIA.get(chave, chave)]


def mapa_niveis():
    ps = []
    for g in _malha:
        m = POR_CODIGO.get(int(g["cod"]))
        cls = f"nv{m['nv']}" if m and m["nv"] is not None else "nd"
        ps.append(f'<path d="{g["d"]}" class="{cls}" data-cod="{g["cod"]}"><title>{e(g["nome"])}</title></path>')
    return (f'<svg class="mapa-nivel__svg" id="mapa-niveis" viewBox="0 0 {LARGURA:.0f} {ALTURA:.0f}" role="img" '
            f'aria-label="Mapa dos municípios da Bahia coloridos pelo nível no ICA {VALORES["ica_ano"]}. A legenda traz a quantidade de municípios em cada nível. Para escolher um município pelo teclado, use o campo de busca.">'
            f'<g id="mapa-muns">{"".join(ps)}</g><path class="mapa-nivel__contorno" d="{_contorno}"/></svg>')


def legenda_niveis():
    qtd = Counter(m["nv"] for m in MUNICIPIOS)
    sem = sum(int(g["cod"]) not in POR_CODIGO for g in _malha)
    assert sum(qtd.values()) + sem == TOTAL_BAHIA
    li = [f'<li><i class="nv{k}" aria-hidden="true"></i><span>{e(t)} <small>({e(f)})</small></span><b>{qtd.get(k, 0)}</b></li>' for k, t, f in NIVEIS]
    li.append(f'<li><i class="nd" aria-hidden="true"></i><span>Sem resultados</span><b>{sem}</b></li>')
    return "".join(li)


def mapa_par():
    nomes = C["par_municipios"]
    alvo = {codigo(n) for n in nomes}
    malha, w, h = geo.municipios(440, tol=0.006)
    contorno, _, _ = geo.outline(440)
    ps = "".join(f'<path d="{g["d"]}"' + (f' class="par" tabindex="0" data-cod="{g["cod"]}"' if int(g["cod"]) in alvo else "")
                 + f'><title>{e(g["nome"])}</title></path>' for g in malha)
    return (f'<svg class="mapa-par mapa-par--grande" viewBox="0 0 {w:.0f} {h:.0f}" role="group" '
            f'aria-label="Mapa da Bahia com os {len(alvo)} municípios do PAR em 2026: {e(", ".join(nomes))}.">'
            f'<g>{ps}</g><path class="mapa-par__contorno" d="{contorno}"/></svg>')


def par_lista():
    return "".join(f'<li><button type="button" data-par="{codigo(n)}">{e(n)}</button></li>' for n in C["par_municipios"])


# ---------------------------------------------------------------- encontros, Prêmio e membros
def encontros_tabela():
    linhas = []
    for x in C["encontros"]:
        d, foto = datetime.date.fromisoformat(x["data"]), x["foto"]
        linhas.append(
            f'<tr data-data="{x["data"]}" data-municipio="{e(geo.norm(x["cidade"]))}" data-participantes="{x["participantes"]}">'
            f'<td class="enc__foto"><img src="/assets/imagens/{foto["arquivo"]}" alt="{e(foto["alt"])}" width="{foto["largura"]}" height="{foto["altura"]}" loading="lazy"></td>'
            f'<th scope="row" class="enc__mun">{e(x["cidade"])}</th>'
            f'<td class="enc__data"><span class="hand">{d:%d/%m}</span><span class="visually-hidden"> de {d.year}</span></td>'
            f'<td class="enc__local">{e(x["local"])}</td>'
            f'<td class="enc__part"><b>{x["participantes"]}</b> <span class="enc__rot">participantes</span></td>'
            f'<td class="enc__album"><a href="{e(x["album"])}" data-album="{e(x["album"].rstrip("/").rsplit("/", 1)[-1])}" data-album-titulo="Encontro territorial de {e(x["cidade"])} — {d:%d/%m/%Y}" aria-haspopup="dialog">Ver álbum de fotos</a></td></tr>')
    return "\n".join(linhas)


def premio_lista(nomes):
    return "".join(f'<li data-cod="{codigo(n)}">{e(n)}</li>' for n in nomes)


def logos_faixa():
    out = []
    for it in C["integrantes"]:
        alta = " logos__item--tall" if it.get("alta") else ""
        out.append(f'<li class="logos__item{alta}"><em class="logos__papel">{e(it.get("papel") or "Membro")}</em>'
                   f'<img src="/assets/imagens/logos/{it["logo"]}" alt="{e(it["nome"])}" decoding="async"></li>')
    return "\n".join(out)


def logos_grade():
    return "\n".join(
        f'<li class="integ"><div class="integ__logo"><img src="/assets/imagens/logos/{it["logo"]}" alt="{e(it["nome"])}" loading="lazy"></div>'
        f'<p class="integ__papel">{e(it.get("papel") or "Membro")}</p><p class="integ__nome">{e(it["nome"])}</p></li>' for it in C["integrantes"])


# ---------------------------------------------------------------- Instagram
def instagram(rodape=False):
    url = C.get("instagram_url")
    if not url:
        return ""
    perfil = url.rstrip("/").rsplit("/", 1)[-1]
    fim = '<span class="visually-hidden"> (abre em nova aba)</span>' if rodape else EXT
    return (f'<a class="insta-cta{" insta-cta--footer" if rodape else ""}" href="{e(url)}" target="_blank" rel="noopener">'
            '<svg class="insta-cta__ico" aria-hidden="true" viewBox="0 0 24 24" width="26" height="26"><rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4.2" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.4" cy="6.6" r="1.3" fill="currentColor"/></svg>'
            f'<span><small>Siga no Instagram</small><b>@{e(perfil)}</b></span>{fim}</a>')


# ---------------------------------------------------------------- Política de Privacidade (texto oficial, PL-CORP.001)
def _item(t):
    m = re.match(r"^([^:;.]{2,70}):\s+(.+)$", t)
    return f"<strong>{e(m[1])}:</strong> {e(m[2])}" if m else e(t)


def politica():
    """Devolve (corpo, sumário)."""
    blocos, corpo, sumario, i = POLITICA["blocos"], [], [], 0
    while i < len(blocos):
        tipo, txt, extra = blocos[i]
        if tipo in ("li", "li2"):
            itens = []
            while i < len(blocos) and (blocos[i][0] == "li2" or (blocos[i][0] == "li" and blocos[i][2] == extra)):
                if blocos[i][0] == "li2" and itens:
                    itens[-1][1].append(e(blocos[i][1]))
                else:
                    itens.append([_item(blocos[i][1]), []])
                i += 1
            lis = "".join(f'<li>{t}{"<ul>" + "".join(f"<li>{s}</li>" for s in sub) + "</ul>" if sub else ""}</li>' for t, sub in itens)
            corpo.append(f'<ol class="pol__lista" type="a">{lis}</ol>' if extra == "ol" else f'<ul class="pol__lista">{lis}</ul>')
            continue
        if tipo == "h2":
            titulo = txt.split(". ", 1)[1].rstrip(":")
            curto = titulo.capitalize().replace("(si)", "(SI)").replace("fieb", "FIEB")
            sumario.append(f'<li><a href="#pol-{extra}"><span class="hand">{extra}.</span> {e(curto)}</a></li>')
            corpo.append(f'<h2 id="pol-{extra}" class="pol__h2"><span class="hand" aria-hidden="true">{extra}.</span> {e(titulo)}</h2>')
        elif tipo == "h3":
            corpo.append(f'<h3 class="pol__h3">{e(txt)}</h3>')
        elif tipo == "quote":
            corpo.append(f'<blockquote class="pol__citacao"><p>{e(txt)}</p></blockquote>')
        else:
            corpo.append(f'<p>{f"<strong>{e(extra)}</strong> " if extra else ""}{e(txt)}</p>')
        i += 1
    return "\n".join(corpo), "".join(sumario)


_corpo, _sumario = politica()
COMPONENTES = {
    "MAPA_NIVEIS": mapa_niveis(), "LEGENDA_NIVEIS": legenda_niveis(),
    "MAPA_PAR_GRANDE": mapa_par(), "PAR_LISTA": par_lista(),
    "ENCONTROS_TABELA": encontros_tabela(), "LOGOS": logos_faixa(), "LOGOS_GRADE": logos_grade(),
    "INSTA_CTA": instagram(), "INSTA_RODAPE": instagram(rodape=True),
    "POL_CORPO": _corpo, "POL_TOC": _sumario, "POL_TITULO": e(POLITICA["titulo"]), "POL_CODIGO": POLITICA["codigo"],
    "POL_VERSAO": POLITICA["versao"], "POL_APROVACAO": data_br(POLITICA["aprovacao"]), "POL_APROVADO_POR": e(POLITICA["aprovado_por"]),
}
for _ano, _ed in C["premio"].items():
    for _cat, _nomes in _ed["categorias"].items():
        COMPONENTES[f"PREMIO_{_ano}_{geo.norm(_cat).replace(' ', '_').upper()}"] = premio_lista(_nomes)


# ---------------------------------------------------------------- dados usados pelo mapa da página inicial
def dados_municipios():
    sem_resultado = [{"c": int(g["cod"]), "n": g["nome"], "sem": True} for g in _malha if int(g["cod"]) not in POR_CODIGO]
    ica = {"ano": ICA["ano"], "m": MUNICIPIOS + sem_resultado}
    acoes = {"par": [codigo(n) for n in C["par_municipios"]],
             "encontros": [[codigo(x["cidade"]), x["cidade"], x["data"]] for x in C["encontros"]],
             "premio": {ano: {cat: [codigo(n) for n in nomes] for cat, nomes in ed["categorias"].items()} for ano, ed in C["premio"].items()}}
    return {"MBE_ICA": ica, "MBE_ACOES": acoes}
