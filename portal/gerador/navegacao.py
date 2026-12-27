"""Menus, trilha "Você está em", sequência de páginas e mapa do rodapé, gerados de dados/navegacao.json.
Os endereços são sempre a rota (ex.: /acoes/premio); paginas.py troca pela URL final."""
import html

from .dados import NAV

e = html.escape
CHEV = '<svg aria-hidden="true" viewBox="0 0 24 24" width="16" height="16"><path d="m6 9 6 6 6-6" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"/></svg>'

TRILHA = {}     # rota -> [(rótulo, rota ou None), ...]
SEQUENCIA = []  # [(rótulo, rota), ...] na ordem do menu


def _percorrer(itens, caminho, no_menu):
    for it in itens:
        aqui = caminho + [(it["label"], it.get("url"))]
        if it.get("url"):
            TRILHA[it["url"]] = aqui
            if no_menu and it["url"] != "/":
                SEQUENCIA.append((it["label"], it["url"]))
        _percorrer(it.get("filhos", []), aqui, no_menu)


_percorrer(NAV["principal"], [], True)
_percorrer(NAV["rodape"], [], False)
ROTAS = list(TRILHA)


def trilha(rota):
    itens = [("Início", "/")] + TRILHA.get(rota, [("Página não encontrada", None)])
    li = []
    for k, (rotulo, r) in enumerate(itens):
        if k == len(itens) - 1:
            li.append(f'<li aria-current="page">{e(rotulo)}</li>')
        elif r:
            li.append(f'<li><a href="{r}">{e(rotulo)}</a></li>')
        else:
            li.append(f"<li>{e(rotulo)}</li>")
    return f'<nav class="breadcrumb" aria-label="Você está em"><ol>{"".join(li)}</ol></nav>'


def sequencia(rota):
    """Links "página anterior" e "próxima página" (só para as páginas do menu principal)."""
    rotas = [r for _, r in SEQUENCIA]
    if rota not in rotas:
        return ""
    i = rotas.index(rota)
    ant = SEQUENCIA[i - 1] if i > 0 else ("Página inicial", "/")
    h = '<nav class="pg-seq" aria-label="Continue no caderno"><div class="wrap pg-seq__in">'
    h += f'<a class="pg-seq__ant" href="{ant[1]}" rel="prev"><span class="hand">página anterior</span><b>{e(ant[0])}</b></a>'
    if i + 1 < len(SEQUENCIA):
        rotulo, prox = SEQUENCIA[i + 1]
        h += (f'<a class="pg-seq__prox" href="{prox}" rel="next"><span class="hand">próxima página</span>'
              f'<b>{e(rotulo)}</b><small>{e(TRILHA[prox][0][0])}</small></a>')
    return h + "</div></nav>"


def _link(it, atual):
    cur = ' aria-current="page"' if it["url"] == atual else ""
    return f'<a href="{it["url"]}"{cur}>{e(it["label"])}</a>'


def _contem(item, atual):
    return any(f.get("url") == atual or _contem(f, atual) for f in item.get("filhos", []))


def _subitens(filhos, atual):
    out = []
    for c in filhos:
        netos = "".join(f"<li>{_link(n, atual)}</li>" for n in c.get("filhos", []))
        out.append(f'<li class="nav-l2">{_link(c, atual)}' + (f'<ul class="nav-l3">{netos}</ul>' if netos else "") + "</li>")
    return "\n".join(out)


def _menu(atual, p, com_filhos):
    """p: prefixo das classes ("nav" no computador, "m" no celular)."""
    out = [f'<ul class="{p}-l1">']
    for i, topo in enumerate(NAV["principal"]):
        if topo.get("menu") is False:
            continue
        if "filhos" in topo:
            out.append(com_filhos(i, topo, _contem(topo, atual)))
        else:
            cur = ' aria-current="page"' if topo["url"] == atual else ""
            out.append(f'<li><a class="{p}-l1__link" href="{topo["url"]}"{cur}>{e(topo["label"])}</a></li>')
    return "\n".join(out + ["</ul>"])


def menu_computador(atual):
    def item(i, topo, ativo):
        return (f'<li><button type="button" class="nav-l1__btn{" is-section" if ativo else ""}" aria-expanded="false" aria-controls="mega-{i}">{e(topo["label"])}{CHEV}</button>\n'
                f'<div class="mega" id="mega-{i}" hidden><div class="wrap mega__inner">\n'
                f'<div class="mega__intro"><h2>{e(topo["label"])}</h2><p>{e(topo.get("descricao", ""))}</p></div>\n'
                f'<ul class="mega__cols">\n{_subitens(topo["filhos"], atual)}\n</ul></div></div></li>')
    return _menu(atual, "nav", item)


def menu_celular(atual):
    def item(i, topo, ativo):
        return (f'<li><button type="button" class="m-l1__btn{" is-section" if ativo else ""}" aria-expanded="{"true" if ativo else "false"}" aria-controls="msub-{i}">{e(topo["label"])}{CHEV}</button>\n'
                f'<div class="m-sub" id="msub-{i}"{"" if ativo else " hidden"}><ul>\n{_subitens(topo["filhos"], atual)}\n</ul></div></li>')
    return _menu(atual, "m", item)


def mapa_rodape(atual):
    cols = []
    for topo in NAV["principal"]:
        if "filhos" not in topo:
            continue
        li = []
        for c in topo["filhos"]:
            netos = "".join(f"<li>{_link(n, atual)}</li>" for n in c.get("filhos", []))
            li.append(f"<li>{_link(c, atual)}" + (f"<ul>{netos}</ul>" if netos else "") + "</li>")
        cols.append(f'<div class="f-col"><h2>{e(topo["label"])}</h2><ul>{"".join(li)}</ul></div>')
    return "\n".join(cols)


def links_legais(atual):
    return "\n".join(f"<li>{_link(it, atual)}</li>" for it in NAV["rodape"])
