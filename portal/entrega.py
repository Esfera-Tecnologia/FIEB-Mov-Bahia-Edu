#!/usr/bin/env python3
"""Gera a versão entregue ao cliente: site em HTML, CSS e JavaScript legíveis, sem etapa
de build, e o serviço do Fale conosco em servico-contato/ (cópia de api/).

    python3 entrega.py <pasta de saída nova>

Usa o mesmo conteúdo do build.py. Diferenças: caminhos relativos (funciona em qualquer pasta do servidor), CSS e
JavaScript sem compactar, configuração em assets/js/config.js, formulário visível e sem CAPTCHA nem web.config."""
import json
import pathlib
import re
import shutil
import sys

from gerador import recursos
from gerador.componentes import dados_municipios
from gerador.dados import RAIZ, RECURSOS, C, configuracao
from gerador.paginas import Gerador

BLOCOS = [("Cabeçalho", '<header class="site-header"'), ("Menu do celular", '<div class="menu-mobile"'), ("Conteúdo da página", '<main id="conteudo"'),
          ("Membros", '<section class="members'), ("Janela do Painel e das fotos", '<dialog class="painel-modal"'), ("Rodapé", '<footer class="site-footer"'),
          ("Aviso de cookies", '<div class="cookie"')]
TITULO = "Movimento Bahia pela Educação"


def css():
    partes = [(RECURSOS / "estilos" / f).read_text(encoding="utf-8") for f in recursos.ESTILOS]
    return "\n".join(partes).replace('url("fontes/', 'url("../fontes/')


def js():
    t = "\n".join((RECURSOS / "scripts" / f).read_text(encoding="utf-8") for f in recursos.SCRIPTS)
    t = re.sub(r" */\* captcha:inicio \*/.*?/\* captcha:fim \*/\n", "", t, flags=re.S)
    trocas = [
        (r"/\* Base comum.*?\*/\n", ""),
        (r"/\* Configuração gravada pelo build.*?\nconst CFG = .*?;\n",
         '/* Pasta do site e configuração (config.js) */\nconst BASE = new URL("../../", document.currentScript.src).href;\n'
         'const CFG = { ...window.PORTAL, base: BASE, indiceBusca: BASE + "assets/dados/busca.json" };\n'),
        (r"Dados: window\.MBE_ICA, gerado pelo build em dados/municipios\.js\.", "Dados: assets/dados/municipios.js."),
        (r"Envia para o serviço de contato.*?\*/", "Envia para o endereço de contato.endpoint, em config.js. Vazio: avisa que o envio não está disponível. */"),
        (r'href="\$\{esc\(p\.u\)\}"', 'href="${BASE}${esc(p.u)}"'),
        (r", captcha: token,", ","),
        (r" captcha\.renovar\(\);", ""),
    ]
    for de, para in trocas:
        t, n = re.subn(de, lambda m: para, t, flags=re.S)
        if n != 1:
            raise SystemExit(f"entrega.py: trecho esperado uma vez e encontrado {n}: {de}")
    if "captcha" in t.lower():
        raise SystemExit("entrega.py: sobrou CAPTCHA no script")
    corpo = "\n".join("  " + linha if linha else "" for linha in t.strip().split("\n"))
    return f"/* {TITULO} — comportamentos do portal, sem dependências.\n   Cada bloco só age se o elemento dele existir na página. */\n(() => {{\n  \"use strict\";\n{corpo}\n}})();\n"


def config():
    dados = {"painelUrl": C["painel_url"], "email": configuracao("producao")["contato"]["email"]}
    return f"""/* Configuração do portal */
window.PORTAL = {{
  /* Endereço "Publicar na Web" do Power BI. Vazio esconde os botões do Painel. */
  painelUrl: {json.dumps(dados["painelUrl"])},
  contato: {{
    /* Endereço do serviço que envia o Fale conosco (pasta servico-contato/) */
    endpoint: "/api/contato",
    email: {json.dumps(dados["email"])},
  }},
}};
"""


def pagina(txt, nivel):
    txt = re.sub(r"\?v=[0-9a-f]{8}", "", txt)
    txt = re.sub(r'<script type="application/json" id="config-portal">.*?</script>', '<script src="/assets/js/config.js" defer></script>', txt, flags=re.S)
    txt = txt.replace("/assets/portal.css", "/assets/css/portal.css").replace("/assets/portal.js", "/assets/js/portal.js")
    for nome, inicio in BLOCOS:
        txt = txt.replace(inicio, f"\n<!-- {nome} -->\n{inicio}", 1)
    if nivel is not None:  # a 404 aparece em qualquer endereço, então mantém os caminhos a partir da raiz
        sobe = "../" * nivel
        def relativo(m):
            return m[1] + re.sub(r"(^|, )/", lambda k: k[1] + sobe, m[2]) + '"'
        txt = re.sub(r'(\s(?:href|src|srcset)=")(/(?!/)[^"]*)"', relativo, txt)
        txt = txt.replace('href=""', 'href="./"')
    return txt


def main():
    saida = pathlib.Path(sys.argv[1]).resolve()
    if saida.exists():
        raise SystemExit(f"{saida} já existe. Informe uma pasta nova.")
    cfg = configuracao("producao")
    cfg["contato"]["ativo"] = True
    recursos.copiar(saida)
    a = saida / "assets"
    (a / "dados").mkdir()
    (a / "dados/municipios.js").write_text("/* Alfabetização (ICA) e ações do Movimento, por código do IBGE */\n"
        + "".join(f"window.{k} = {recursos.compacto(v)};\n" for k, v in dados_municipios().items()), encoding="utf-8")
    (a / "dados/busca.json").write_text("[]", encoding="utf-8")
    g = Gerador(cfg, recursos.Versoes(saida))
    prontas = [(m, g.montar(m, c)) for m, c in g.paginas]
    indice = [{**i, "u": i["u"].lstrip("/")} for i in g.indice]
    (a / "dados/busca.json").write_text("[\n" + ",\n".join(json.dumps(i, ensure_ascii=False) for i in indice) + "\n]\n", encoding="utf-8")
    for meta, txt in prontas:
        partes = [p for p in meta["rota"].split("/") if p]
        erro = meta["rota"] == "/404"
        destino = saida / "404.html" if erro else saida.joinpath(*partes, "index.html")
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(pagina(txt, None if erro else len(partes)), encoding="utf-8")
    for nome, texto in (("css/portal.css", css()), ("js/portal.js", js()), ("js/config.js", config())):
        (a / nome).parent.mkdir(exist_ok=True)
        (a / nome).write_text(texto, encoding="utf-8")
    (a / "portal.css").unlink()
    (a / "portal.js").unlink()
    (saida / "robots.txt").write_text("User-agent: *\nAllow: /\n", encoding="utf-8")
    shutil.copytree(RAIZ / "api", saida / "servico-contato", ignore=shutil.ignore_patterns("bin", "obj"))
    (saida / ".gitignore").write_text(".DS_Store\nbin/\nobj/\n", encoding="utf-8")
    shutil.copy(RAIZ / "leia-me-entrega.md", saida / "README.md")
    print(f"ok: {len(prontas)} páginas em {saida}")


if __name__ == "__main__":
    main()
