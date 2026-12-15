#!/usr/bin/env python3
"""Converte a planilha CNCA_2025 (aba Página1) em data/municipios-ica.json (RF51, RN13).
Uso: python3 tools/importar_cnca.py data/fontes/CNCA_2025.xlsx
- Percentuais exibidos como estão na planilha (inteiros).
- Metas zeradas ou vazias = dado ausente (seção 7.2 do documento de requisitos).
- A variação 2024–2025 só é gravada quando há resultado de 2024.
Na Fase 2, a mesma regra vira a importação da planilha no CMS."""
import sys, json, pathlib, openpyxl
src = pathlib.Path(sys.argv[1] if len(sys.argv) > 1 else "data/fontes/CNCA_2025.xlsx")
ws = openpyxl.load_workbook(src, data_only=True, read_only=True)["Página1"]
rows = list(ws.iter_rows(values_only=True))
head = [str(h or "").strip() for h in rows[0]]
col = lambda nome: next(i for i, h in enumerate(head) if h.lower().startswith(nome.lower()))
C = {"cod": col("Código Município"), "nome": col("Nome Do Município"),
     "r2023": col("Percentual De Alunos Alfabetizados - 2023"), "r2024": col("Percentual De Alunos Alfabetizados - 2024"),
     "r2025": col("Percentual De Alunos Alfabetizados - 2025"), "nivel": col("Nivel Alfabetização"),
     "part": col("Percentual De Participação"), "faixa": col("Nível De Alfabetização")}
metas = {a: col(f"Meta {a}") for a in range(2024, 2031)}
def num(v):
    if v in (None, ""): return None
    try: return int(round(float(v)))
    except (TypeError, ValueError): return None
out = []
for r in rows[1:]:
    if not r or not r[C["nome"]]: continue
    res = {a: num(r[C[f"r{a}"]]) for a in (2023, 2024, 2025)}
    met = {a: (lambda v: None if not v else v)(num(r[i])) for a, i in metas.items()}
    out.append({
        "c": int(r[C["cod"]]), "n": str(r[C["nome"]]).strip(),
        "r": [res[2023], res[2024], res[2025]],
        "m": [met[a] for a in range(2024, 2031)],
        "nv": num(r[C["nivel"]]), "f": str(r[C["faixa"]] or "").strip(), "p": num(r[C["part"]]),
    })
out.sort(key=lambda x: x["n"])
dst = pathlib.Path(__file__).resolve().parent.parent / "data/municipios-ica.json"
dst.write_text(json.dumps({"fonte": "Indicador Criança Alfabetizada (ICA) — MEC; dados organizados pelo Movimento Bahia pela Educação (planilha CNCA_2025)",
                           "ano": 2025, "municipios": out}, ensure_ascii=False, indent=0), encoding="utf-8")
print(len(out), "municípios ->", dst)
