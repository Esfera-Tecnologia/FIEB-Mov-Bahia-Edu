"""Estilos, scripts, imagens e versão dos arquivos."""
import hashlib
import json
import re
import shutil

import rcssmin
import rjsmin
from PIL import Image

from .dados import RECURSOS

# A ordem importa: nos estilos, o arquivo de baixo prevalece; nos scripts, base.js vem primeiro.
ESTILOS = ["tokens.css", "base.css", "componentes.css", "paginas.css", "inicio.css"]
SCRIPTS = ["base.js", "navegacao.js", "busca.js", "municipio.js", "janela.js", "rolagem.js", "logos.js", "cookies.js",
           "historico.js", "encontros.js", "par.js", "vitrine.js", "premio.js", "fale-conosco.js"]

# Roda antes de a página aparecer: marca que há JavaScript (o Histórico já abre só com o ano mais recente) e liga as
# animações, se a pessoa não pediu menos movimento. Se o script principal falhar, desfaz tudo e o conteúdo fica visível.
SCRIPT_ANIMACAO = ('(function(c){c.add("js");if(!matchMedia("(prefers-reduced-motion: reduce)").matches)c.add("js-anim");'
                   'function f(n,t){setTimeout(function(){if(!window.__mbeReady)c.remove(n)},t)}f("js-anim",3000);f("js",9000)})(document.documentElement.classList);')


def compacto(valor):
    return json.dumps(valor, ensure_ascii=False, separators=(",", ":"))


def copiar(saida):
    """Copia imagens, fontes e marca, e grava portal.css e portal.js."""
    a = saida / "assets"
    a.mkdir(parents=True)
    for pasta in ("imagens", "fontes", "marca"):
        shutil.copytree(RECURSOS / pasta, a / pasta)
    shutil.copy(RECURSOS / "favicon.ico", saida)
    css = "\n".join((RECURSOS / "estilos" / f).read_text(encoding="utf-8") for f in ESTILOS)
    (a / "portal.css").write_text(rcssmin.cssmin(css) + "\n", encoding="utf-8")
    js = "\n".join((RECURSOS / "scripts" / f).read_text(encoding="utf-8") for f in SCRIPTS)
    (a / "portal.js").write_text(rjsmin.jsmin('(() => {\n"use strict";\n' + js + "\n})();") + "\n", encoding="utf-8")


def imagens_responsivas(txt):
    """Foto com versão menor (nome-800.webp) ganha srcset. As capas ocupam até a largura da tela; as demais fotos, até 700 px."""
    def troca(m):
        tag, caminho = m[0], m[1]
        pasta = RECURSOS / "imagens"
        if not (pasta / f"{caminho}-800.webp").exists():
            return tag
        with Image.open(pasta / f"{caminho}.webp") as im:
            largura = im.width
        src = f"/assets/imagens/{caminho}"
        ocupa = f"{largura}px" if caminho.startswith("banners/capa-") else "700px"
        return tag.replace(f'src="{src}.webp"', f'src="{src}.webp" srcset="{src}-800.webp 800w, {src}.webp {largura}w" sizes="(max-width: 959px) 100vw, {ocupa}"')
    return re.sub(r'<img\b[^>]*?\bsrc="/assets/imagens/([\w/-]+)\.webp"[^>]*>', troca, txt)


class Versoes:
    """Acrescenta ?v=<resumo do conteúdo> aos arquivos de /assets, para o navegador guardar em cache por muito tempo
    e baixar de novo só o que mudou. Falha se a página citar um arquivo que não existe."""

    def __init__(self, saida):
        self.saida, self.cache = saida, {}

    def url(self, caminho):
        if caminho not in self.cache:
            arq = self.saida / caminho.lstrip("/")
            if not arq.is_file():
                raise SystemExit(f"Arquivo citado e não encontrado: {caminho}")
            self.cache[caminho] = f"{caminho}?v={hashlib.sha256(arq.read_bytes()).hexdigest()[:8]}"
        return self.cache[caminho]

    def aplicar(self, txt):
        return re.sub(r'(?<=["\s])/assets/[\w./-]+\.\w+(?=["\s])', lambda m: self.url(m[0]), txt)
