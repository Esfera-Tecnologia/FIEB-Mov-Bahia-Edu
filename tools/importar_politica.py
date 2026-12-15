#!/usr/bin/env python3
"""Converte a PL-CORP.001 v02 (Política de Segurança da Informação e Privacidade do Sistema FIEB)
em data/politica-privacidade.json, para a página Política de Privacidade (RF44).
- Usa o texto do PDF (pdftotext -layout), sem o cabeçalho de assinatura das páginas
  e sem o "Manifesto de assinaturas" (que traz CPF parcial, IP e geolocalização dos signatários).
- Mantém a redação integral das seções 1 a 13.
Uso: python3 tools/importar_politica.py data/fontes/PL-CORP-001-...pdf"""
import sys, re, json, subprocess, pathlib, html
src = sys.argv[1]
txt = subprocess.run(["pdftotext", "-layout", src, "-"], capture_output=True, text=True, check=True).stdout
CAB = ("Documento assinado no Assinador", "PL-CORP.001 V.02", "Política de Segurança da Informação e Privacidade", "do Sistema FIEB", "Aprovado por")
linhas = []
for l in txt.replace("\f", "\n").split("\n"):
    s = l.strip()
    if s.startswith("MANIFESTO DE"): break
    if s.startswith(CAB[0]) or s.startswith(CAB[4]) or s in CAB[1:4]: continue
    linhas.append(s)
UP = re.compile(r"^[A-ZÁÉÍÓÚÂÊÔÃÕÇ0-9 ()/:,.\-]+$")
blocos = []  # (tipo, texto, extra)
cur = None
def fecha():
    global cur
    if cur: blocos.append(cur); cur = None
for s in linhas:
    if not s:
        if cur and cur[0] in ("p", "quote"): fecha()
        continue
    s = re.sub(r"\s{2,}", " ", s)
    m = re.match(r"^(\d+)\. (.+)$", s)
    if m and UP.match(m.group(2)):
        fecha(); blocos.append(["h2", s, m.group(1)]); continue
    if blocos and blocos[-1][0] == "h2" and cur is None and UP.match(s) and len(s) > 3:
        blocos[-1][1] += " " + s; continue
    m = re.match(r"^(\d+\.\d+)\. (.+)$", s)
    if m:
        fecha()
        rest = m.group(2)
        if ":" in rest and not rest.endswith(":"):
            lab, txt2 = rest.split(":", 1); cur = ["p", txt2.strip(), f"{m.group(1)}. {lab.strip()}:"]
        else:
            blocos.append(["h3", s, m.group(1)])
        continue
    if s.startswith("•"):
        fecha(); cur = ["li", s.lstrip("• ").strip(), "ul"]; continue
    if re.match(r"^o\s+\S", s) and blocos and (cur and cur[0] == "li" or blocos[-1][0] in ("li", "li2")):
        fecha(); cur = ["li2", s[1:].strip(), "ul"]; continue
    m = re.match(r"^([a-h])\) (.+)$", s)
    if m:
        fecha(); cur = ["li", m.group(2), "ol"]; continue
    if s.startswith("A segurança da informação é alcançada"):
        fecha(); cur = ["quote", s, None]; continue
    if cur and cur[0] in ("li", "li2", "p", "quote"):
        cur[1] += " " + s
    else:
        fecha(); cur = ["p", s, None]
fecha()
# título de subseção que continua na linha seguinte (ex.: 5.6)
for i in range(len(blocos) - 1):
    if blocos[i] and blocos[i + 1] and blocos[i][0] == "h3" and blocos[i + 1][0] == "p" and blocos[i + 1][1][:1].islower() and not blocos[i + 1][2]:
        blocos[i][1] += " " + blocos[i + 1][1]; blocos[i + 1] = None
blocos = [b for b in blocos if b]
# limpeza de espaços
for b in blocos:
    b[1] = re.sub(r"\s+", " ", b[1]).strip()
dst = pathlib.Path(__file__).resolve().parent.parent / "data/politica-privacidade.json"
dst.write_text(json.dumps({"titulo": "Política de Segurança da Informação e Privacidade do Sistema FIEB",
    "codigo": "PL-CORP.001", "versao": "02", "aprovacao": "2024-12-19", "aprovado_por": "Carlos Henrique de Oliveira Passos",
    "blocos": blocos}, ensure_ascii=False, indent=0), encoding="utf-8")
print(len(blocos), "blocos ->", dst)
