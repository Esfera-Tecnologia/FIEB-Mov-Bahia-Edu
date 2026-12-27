"""Monta cada página: conteúdo + layout, links finais, índice da busca e dados para buscadores e redes sociais."""
import html
import json
import re

from . import navegacao as nav
from .componentes import COMPONENTES
from .dados import CONTEUDO, C, VALORES
from .recursos import SCRIPT_ANIMACAO, compacto, imagens_responsivas
from .servidor import captcha

e = html.escape
META = re.compile(r"<!--\s*@pagina\s*(\{.*?\})\s*-->", re.S)
SECAO_CAPA = re.compile(r"<!-- @secao Capa -->\n(.*?)<!-- @fim -->\n", re.S)
NOME_SITE = "Movimento Bahia pela Educação"
SCRIPTS_DADOS = {"ica": '<script src="/assets/dados/municipios.js" defer></script>\n'}


def url(rota, base):
    """/acoes/premio -> <base>acoes/premio/"""
    return base if rota == "/" else base + rota.strip("/") + "/"


def _incluir(txt, trocas):
    """Resolve <partial name="_Nome" /> (mesma escrita do ASP.NET Core Razor) com compartilhados/_Nome.html.
    trocas: {"_Nome": "_Outro"} usa outro arquivo; {"_Nome": None} deixa o trecho fora da página."""
    def troca(m):
        nome = trocas.get(m[1], m[1])
        if nome is None:
            return ""
        arq = CONTEUDO / "compartilhados" / f"{nome}.html"
        if not arq.is_file():
            raise SystemExit(f"Include não encontrado: {arq.name}")
        return _incluir(re.sub(r"^<!--.*?-->\n", "", arq.read_text(encoding="utf-8"), flags=re.S).rstrip("\n"), trocas)
    return re.sub(r'<partial name="(\w+)" />', troca, txt)


def _preencher(txt, onde):
    for k, v in COMPONENTES.items():
        txt = txt.replace("{{" + k + "}}", v)
    def valor(m):
        if m[1] not in VALORES:
            raise SystemExit(f"{onde}: valor desconhecido {m[0]}")
        return str(VALORES[m[1]])
    return re.sub(r"\{\{([a-z_]+)\}\}", valor, txt)


def _links(txt, onde, base):
    """Troca a rota pela URL final e interrompe o build se a rota não existir. Também aplica a base em /assets."""
    def troca(m):
        rota, resto = m[1], m[2]
        if rota.startswith("/assets/") or rota == "/favicon.ico":
            return m[0]
        if rota not in nav.TRILHA:
            raise SystemExit(f"{onde}: link para página inexistente: {rota}")
        return f'href="{url(rota, "/")}{resto}"'
    txt = re.sub(r'href="(/[^"#?]*)([#?][^"]*)?"', lambda m: troca([m[0], m[1], m[2] or ""]), txt)
    if base != "/":
        txt = re.sub(r'(href="|src="|srcset="|, )/(?!/)', lambda m: m[1] + base, txt)
    return txt


def _texto_busca(main):
    t = re.sub(r"<!--.*?-->|<(script|style|svg|nav)[^>]*>.*?</\1>", " ", main, flags=re.S)
    t = re.sub(r'<[^>]*\bdata-busca="nao"[^>]*>.*?</[a-z0-9]+>', " ", t, flags=re.S)
    t = re.sub(r"<[^>]+>", " ", t)
    return re.sub(r"\s+", " ", html.unescape(t)).strip()


class Gerador:
    def __init__(self, cfg, versoes):
        self.cfg, self.versoes = cfg, versoes
        self.paginas, self.indice = [], []
        for arq in sorted((CONTEUDO / "paginas").glob("*.html")):
            txt = arq.read_text(encoding="utf-8")
            meta = json.loads(META.search(txt)[1])
            meta["id"] = arq.stem
            self.paginas.append((meta, self._conteudo(META.sub("", txt, count=1).strip(), meta)))
        rotas = [m["rota"] for m, _ in self.paginas if m["rota"] != "/404"]
        if sorted(rotas) != sorted(nav.ROTAS):
            raise SystemExit(f"Páginas e menu não batem: {sorted(set(rotas) ^ set(nav.ROTAS))}")

    def _conteudo(self, main, meta):
        rota, contato, capa = meta["rota"], self.cfg["contato"], meta.get("capa", {})
        secao = SECAO_CAPA.search(main)
        main = SECAO_CAPA.sub("", main)
        main = _incluir(main, {"_Contato": "_ContatoFormulario" if contato["ativo"] else "_ContatoEmail"})
        imagem = capa.get("imagem")
        for k, v in {
            "CAPA_TITULO": capa.get("titulo", ""),
            "CAPA_CLASSES": (" pg-capa--imagem" if imagem else "") + (" pg-capa--curta" if capa.get("curta") else ""),
            "CAPA_IMAGEM": (f'<figure class="pg-capa__fundo"><img src="/assets/imagens/{imagem}" alt="{e(capa["alt"])}" '
                            'width="2070" height="900" fetchpriority="high"></figure>') if imagem else "",
            "SECAO_CAPA": secao[1].strip() if secao else "",
            "BREADCRUMB": nav.trilha(rota),
            "CONTATO_EMAIL": e(contato["email"]),
            "CAPTCHA": '<div class="fc-captcha" id="fc-captcha"></div>' if captcha(self.cfg) else "",
        }.items():
            main = main.replace("{{" + k + "}}", v)
        if not contato["ativo"]:
            main = main.replace("pelo formulário ou pelos contatos", "pelos contatos")
        main = _preencher(main, meta["id"])
        if rota in nav.TRILHA and rota != "/":
            rotulos = [r for r, _ in nav.TRILHA[rota]]
            main = main.replace("</main>", nav.sequencia(rota) + "\n</main>")
            self.indice.append({"t": meta.get("busca_titulo", rotulos[-1]), "s": " › ".join(rotulos[:-1]) or "Portal",
                                "u": url(rota, self.cfg["base"]), "x": _texto_busca(main)})
        return main

    def _cabeca(self, meta):
        """Indicações para buscadores e redes sociais. As que exigem endereço completo só saem com site_url preenchido."""
        out = [f'<meta property="og:type" content="website">', f'<meta property="og:locale" content="pt_BR">',
               f'<meta property="og:site_name" content="{NOME_SITE}">',
               f'<meta property="og:title" content="{e(meta["titulo"])}">',
               f'<meta property="og:description" content="{e(meta["descricao"])}">',
               '<meta name="twitter:card" content="summary_large_image">', '<meta name="theme-color" content="#ffffff">']
        if meta["rota"] == "/404" or not self.cfg["indexar"]:
            out.append('<meta name="robots" content="noindex, nofollow">')
        elif self.cfg["site_url"]:
            fim = self.cfg["site_url"] + url(meta["rota"], self.cfg["base"])
            img = self.cfg["site_url"] + self.cfg["base"] + "assets/imagens/compartilhamento.jpg"
            out += [f'<link rel="canonical" href="{e(fim)}">', f'<meta property="og:url" content="{e(fim)}">',
                    f'<meta property="og:image" content="{e(img)}">', '<meta property="og:image:width" content="1200">',
                    '<meta property="og:image:height" content="630">']
        return "\n".join(out)

    def _config_navegador(self):
        c, b = self.cfg, self.cfg["base"]
        return compacto({
            "base": b, "indiceBusca": b.rstrip("/") + self.versoes.url("/assets/dados/busca.json"),
            "painelUrl": C["painel_url"] if C["painel_publicado"] else "",
            "contato": {"endpoint": c["contato"]["endpoint"], "email": c["contato"]["email"], "captcha": captcha(c)},
        }).replace("</", "<\\/")

    def montar(self, meta, main):
        rota = meta["rota"]
        out = _incluir('<partial name="_Layout" />', {"_Membros": None} if meta.get("sem_faixa_logos") else {})
        for k, v in {
            "NAV_DESKTOP": nav.menu_computador(rota), "NAV_MOBILE": nav.menu_celular(rota),
            "FOOTER_MAP": nav.mapa_rodape(rota), "FOOTER_LEGAL": nav.links_legais(rota),
            "PG_TITULO": e(meta["titulo"]), "PG_DESCRICAO": e(meta["descricao"]), "PG_ID": meta["id"],
            "CUR_FALE": ' aria-current="page"' if rota == "/participe/fale-conosco" else "",
            "CABECA": self._cabeca(meta), "SCRIPT_ANIMACAO": SCRIPT_ANIMACAO,
            "SCRIPTS_PAGINA": "".join(SCRIPTS_DADOS[d] for d in meta.get("dados", [])),
        }.items():
            out = out.replace("{{" + k + "}}", v)
        out = _preencher(out, "_Layout.html").replace("{{MAIN}}", main)
        out = self.versoes.aplicar(imagens_responsivas(out))
        out = _links(out, meta["id"], self.cfg["base"]).replace("{{CONFIG_JSON}}", self._config_navegador())
        if sobra := re.search(r"\{\{[^}]+\}\}", out):
            raise SystemExit(f'{meta["id"]}: marcador sem valor: {sobra[0]}')
        out = re.sub(r"<!--.*?-->", "", out, flags=re.S)
        return re.sub(r"\n\s*\n+", "\n", out).strip() + "\n"
