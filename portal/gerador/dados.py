"""Leitura do conteúdo e da configuração (pasta conteudo/)."""
import datetime
import json
import pathlib

RAIZ = pathlib.Path(__file__).resolve().parent.parent
CONTEUDO = RAIZ / "conteudo"
RECURSOS = RAIZ / "recursos"

MES3 = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def ler(caminho):
    return json.loads((CONTEUDO / caminho).read_text(encoding="utf-8"))


def _mesclar(base, novo):
    for k, v in novo.items():
        if isinstance(v, dict) and isinstance(base.get(k), dict):
            _mesclar(base[k], v)
        else:
            base[k] = v
    return base


def configuracao(ambiente):
    """portal.json e, fora de produção, as diferenças de portal.<ambiente>.json."""
    cfg = ler("portal.json")
    if ambiente != "producao":
        _mesclar(cfg, ler(f"portal.{ambiente}.json"))
    if not (cfg["base"].startswith("/") and cfg["base"].endswith("/")):
        raise SystemExit('portal.json: "base" precisa começar e terminar com "/".')
    cfg["site_url"] = cfg["site_url"].rstrip("/")
    return cfg


NAV = ler("dados/navegacao.json")
C = ler("dados/conteudo.json")
ICA = ler("dados/municipios-ica.json")
POLITICA = ler("dados/politica-privacidade.json")

MUNICIPIOS = ICA["municipios"]
POR_CODIGO = {m["c"]: m for m in MUNICIPIOS}


def data_br(iso):
    return datetime.date.fromisoformat(iso).strftime("%d/%m/%Y")


# Valores usados nos textos das páginas como {{ica_ba}}, {{ranking}} etc.
VALORES = {
    "ica_ba": C["bahia"]["ica"],
    "ica_ano": C["bahia"]["ano"],
    "ranking": C["bahia"]["ranking"],
    "dist_meta": 80 - C["bahia"]["ica"],
}
