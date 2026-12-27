#!/usr/bin/env python3
"""Gera o portal Movimento Bahia pela Educação (Fase 1, site estático).

    pip install -r requirements.txt
    python3 build.py                                       # produção, em site/
    python3 build.py --ambiente homologacao --saida saida  # homologação (não indexada, com o formulário)

Entrada: conteudo/ (páginas, layout, dados, configuração) e recursos/ (estilos, scripts, imagens, fontes).
Não edite a pasta de saída: ela é refeita a cada geração. Veja o README.
"""
import argparse
import pathlib
import shutil

from gerador import recursos, servidor
from gerador.componentes import dados_municipios
from gerador.dados import RAIZ, configuracao
from gerador.paginas import Gerador, url
from gerador.recursos import compacto


def main():
    ap = argparse.ArgumentParser(description="Gera o portal")
    ap.add_argument("--ambiente", choices=["producao", "homologacao"], default="producao")
    ap.add_argument("--saida", default="site", type=pathlib.Path)
    ap.add_argument("--base", help='caminho do site no servidor, se não for a raiz (ex.: "/portal/")')
    args = ap.parse_args()

    cfg = configuracao(args.ambiente)
    if args.base:
        cfg["base"] = args.base
    saida = (RAIZ / args.saida).resolve()
    if saida.exists():
        if saida == RAIZ or not (saida / "web.config").exists():  # só apaga o que o próprio build gerou
            raise SystemExit(f"{saida} já existe e não é uma saída do build. Escolha outra pasta.")
        shutil.rmtree(saida)
    recursos.copiar(saida)

    dados = saida / "assets/dados"
    dados.mkdir()
    (dados / "municipios.js").write_text("".join(f"window.{k} = {compacto(v)};\n" for k, v in dados_municipios().items()), encoding="utf-8")

    g = Gerador(cfg, recursos.Versoes(saida))
    (dados / "busca.json").write_text(compacto(g.indice), encoding="utf-8")
    for meta, conteudo in g.paginas:
        destino = saida / "404.html" if meta["rota"] == "/404" else saida / meta["rota"].strip("/") / "index.html"
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(g.montar(meta, conteudo), encoding="utf-8")

    (saida / "web.config").write_text(servidor.web_config(cfg), encoding="utf-8")
    (saida / "robots.txt").write_text(servidor.robots(cfg), encoding="utf-8")
    if cfg["site_url"] and cfg["indexar"]:
        (saida / "sitemap.xml").write_text(servidor.sitemap(
            [cfg["site_url"] + url(m["rota"], cfg["base"]) for m, _ in g.paginas if m["rota"] != "/404"]), encoding="utf-8")

    print(f"ok: {len(g.paginas)} páginas em {saida} · ambiente {args.ambiente}")
    if not cfg["site_url"]:
        print('aviso: "site_url" vazio em conteudo/portal.json: sem sitemap, endereço canônico e imagem de compartilhamento.')
    if not cfg["contato"]["ativo"]:
        print('aviso: formulário do Fale conosco desligado ("contato.ativo"); a página mostra só os contatos.')


if __name__ == "__main__":
    main()
